"""Embed the bundled font releases and their unmodified OFL texts."""
import base64
from pathlib import Path
import re

FONT_DIR = Path(__file__).resolve().parent / 'fonts'
FONT_FAMILIES = (
    (
        'Carlito', 'carlito', 'Carlito Regular and Bold', 'carlito-font-ofl',
        'https://github.com/google/fonts/tree/main/ofl/carlito',
        (('reference-font-0', '400', 'Carlito-Regular.ttf'),
         ('reference-font-1', '700', 'Carlito-Bold.ttf')),
    ),
    (
        'JetBrains Mono', 'jetbrains', 'JetBrains Mono Regular v2.304', 'jetbrains-mono-font-ofl',
        'https://github.com/JetBrains/JetBrainsMono/tree/v2.304',
        (('reference-font-2', '400', 'JetBrainsMono-Regular.ttf'),),
    ),
)
MANAGED_FONT_ASSETS = {
    key for *_, faces in FONT_FAMILIES for key, _, _ in faces
}


def remove_managed_fonts(doc):
    """Keep the saved document independent from the files added at build time."""
    if 'assets' in doc:
        for key in MANAGED_FONT_ASSETS:
            doc['assets'].pop(key, None)
        if not doc['assets']:
            del doc['assets']
    if 'fonts' in doc:
        doc['fonts'] = [font for font in doc['fonts'] if font['asset'] not in MANAGED_FONT_ASSETS]
        if not doc['fonts']:
            del doc['fonts']


def embed_fonts(doc):
    remove_managed_fonts(doc)
    assets = doc.setdefault('assets', {})
    fonts = doc.setdefault('fonts', [])
    notices = []
    for family, folder, label, notice_id, source, faces in FONT_FAMILIES:
        family_dir = FONT_DIR / folder
        for key, weight, filename in faces:
            font_data = base64.b64encode((family_dir / filename).read_bytes()).decode('ascii')
            assets[key] = 'data:font/ttf;base64,' + font_data
            fonts.append(dict(family=family, asset=key, weight=weight, style='normal'))
        license_text = (family_dir / 'OFL.txt').read_text(encoding='utf-8').rstrip()
        notices.append(
            f'    <script type="text/plain" id="{notice_id}">\n'
            f'{label}\nSource: {source}\n\n{license_text}\n'
            '    </script>\n'
        )
    return ''.join(notices)


def install_font_notices(raw, notices):
    pattern = r'(?m)^ *<script type="text/plain" id="(?:carlito|jetbrains-mono)-font-ofl">[\s\S]*?</script>\n'
    raw = re.sub(pattern, '', raw)
    marker = '    <!-- bento-font-notices -->\n'
    if marker in raw:
        return raw.replace(marker, notices, 1)
    if '</head>' not in raw:
        raise ValueError('Bento shell is missing </head>')
    return raw.replace('</head>', notices + '</head>', 1)
