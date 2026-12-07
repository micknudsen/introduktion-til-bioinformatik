"""Integration checks for a standalone Bento build from tracked sources."""
import base64
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path('src/build_deck.py')
ARTIFACT = Path('output/Introduktion-til-klinisk-bioinformatik.bento.html')
DOC_BLOCK = re.compile(r'<script[^>]*id="bento-doc"[^>]*>(.*?)</script>', re.S)


class BuildTests(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        shutil.copytree(ROOT / 'src', self.root / 'src', ignore=shutil.ignore_patterns('__pycache__'))

    def run_builder(self, *args, check=True):
        return subprocess.run(
            [sys.executable, SCRIPT, *args],
            cwd=self.root, capture_output=True, text=True, check=check,
        )

    def test_build_recreates_the_complete_document(self):
        self.assertFalse((self.root / ARTIFACT).exists())
        self.run_builder()
        generated = (self.root / ARTIFACT).read_bytes()
        html = generated.decode('utf-8')
        doc = json.loads(DOC_BLOCK.search(html)[1])
        source = json.loads((self.root / 'src/deck.json').read_text(encoding='utf-8'))

        # Full equality covers slide order, notes, linked states and native Bento effects.
        self.assertEqual(doc['slides'], source['slides'])
        self.assertTrue(any(slide.get('stateOf') for slide in doc['slides']))
        self.assertTrue(any(
            element.get('fx') for slide in doc['slides'] for element in slide['elements']
        ))
        for family, weight, filename in (
            ('Carlito', '400', 'carlito/Carlito-Regular.ttf'),
            ('Carlito', '700', 'carlito/Carlito-Bold.ttf'),
            ('JetBrains Mono', '400', 'jetbrains/JetBrainsMono-Regular.ttf'),
        ):
            asset = next(f['asset'] for f in doc['fonts'] if (f['family'], f['weight']) == (family, weight))
            encoded = doc['assets'][asset].partition(',')[2]
            self.assertEqual(base64.b64decode(encoded, validate=True),
                             (self.root / 'src/fonts' / filename).read_bytes())
        for folder, notice_id in (('carlito', 'carlito-font-ofl'), ('jetbrains', 'jetbrains-mono-font-ofl')):
            license_text = (self.root / 'src/fonts' / folder / 'OFL.txt').read_text(encoding='utf-8')
            self.assertEqual(html.count(f'id="{notice_id}"'), 1)
            self.assertIn(license_text.rstrip(), html)
        self.assertIn((self.root / 'src/signal-animation.css').read_text(encoding='utf-8'), html)
        self.assertEqual(html.count('id="sequencing-keyboard-navigation"'), 1)

        self.run_builder('--import-bento', ARTIFACT)
        self.run_builder()
        self.assertEqual((self.root / ARTIFACT).read_bytes(), generated)

    def test_invalid_animation_reference_does_not_replace_the_source(self):
        source_path = self.root / 'src/deck.json'
        original = source_path.read_bytes()
        doc = json.loads(original)
        state = next(slide for slide in doc['slides'] if slide.get('stateOf'))
        state['stateOf'] = 'missing-test-slide'
        path = self.root / 'broken.bento.html'
        path.write_text(f'<script id="bento-doc">{json.dumps(doc)}</script>', encoding='utf-8')

        result = self.run_builder('--import-bento', path, check=False)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn('invalid animation parent missing-test-slide', result.stderr)
        self.assertEqual(source_path.read_bytes(), original)
