#!/usr/bin/env python3
"""Build the complete, editable deck from its portable sources."""
import argparse
from html import escape
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from bento_fonts import embed_fonts, install_font_notices, remove_managed_fonts
from install_keyboard_navigation import install_navigation

SOURCE = Path(__file__).resolve().parent
DECK_JSON = SOURCE / 'deck.json'
SHELL_HTML = SOURCE / 'bento-shell.html'
OUTPUT = SOURCE.parent / 'output' / 'Introduktion-til-klinisk-bioinformatik.bento.html'
DOC_BLOCK = re.compile(r'<script\b[^>]*\bid=["\']bento-doc["\'][^>]*>(.*?)</script>', re.S)


def find_document(raw):
    blocks = list(DOC_BLOCK.finditer(raw))
    if len(blocks) != 1:
        raise ValueError('Expected exactly one bento-doc block')
    return blocks[0]


def validate(doc):
    if doc.get('format') != 'bento/slides' or not doc.get('slides'):
        raise ValueError('Expected a Bento presentation with at least one slide')
    if doc.get('collab'):
        raise ValueError('Save an offline copy before importing a shared Bento presentation')
    slides = doc['slides']
    by_id = {slide['id']: slide for slide in slides}
    if len(by_id) != len(slides):
        raise ValueError('The presentation has duplicate slide IDs')
    for slide in slides:
        slide_id = slide['id']
        parent = slide.get('stateOf')
        if parent and (parent == slide_id or parent not in by_id or by_id[parent].get('stateOf')):
            raise ValueError(f'{slide_id}: invalid animation parent {parent}')
        elements = slide['elements']
        if len({element['id'] for element in elements}) != len(elements):
            raise ValueError(f'{slide_id}: duplicate element IDs')
        for element in elements:
            target = element.get('link')
            if target and target not in by_id:
                raise ValueError(f'{slide_id}/{element["id"]}: missing link target {target}')


def write_atomic(path, text):
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
    try:
        temporary.write_bytes(text.encode('utf-8'))
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def import_bento(path):
    raw = path.read_text(encoding='utf-8')
    doc = json.loads(find_document(raw)[1])
    validate(doc)
    remove_managed_fonts(doc)
    write_atomic(DECK_JSON, json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    print(f'Imported {len(doc["slides"])} slides and states into {DECK_JSON.name}')


def build():
    doc = json.loads(DECK_JSON.read_text(encoding='utf-8'))
    validate(doc)
    shell = SHELL_HTML.read_text(encoding='utf-8')
    block = find_document(shell)
    notices = embed_fonts(doc)
    payload = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    raw = shell[:block.start(1)] + '\n' + payload + '\n' + shell[block.end(1):]
    raw = re.sub(r'<title>.*?</title>', lambda _: f'<title>{escape(doc["title"])}</title>', raw, count=1)
    raw = install_navigation(install_font_notices(raw, notices))
    OUTPUT.parent.mkdir(exist_ok=True)
    write_atomic(OUTPUT, raw)
    states = sum(bool(slide.get('stateOf')) for slide in doc['slides'])
    slides = len(doc['slides']) - states
    print(f'Built {slides} slides and {states} animation states: {OUTPUT.relative_to(SOURCE.parent)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--import-bento', metavar='FILE', type=Path,
                        help='Update the editable JSON source from a Bento file without building')
    args = parser.parse_args()
    if args.import_bento:
        import_bento(args.import_bento)
    else:
        build()


if __name__ == '__main__':
    main()
