"""Shared offline utilities; no application writes."""
import hashlib
import json
import re
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_png(path):
    from PIL import Image
    with Image.open(path) as im:
        if im.format != 'PNG':
            raise ValueError(f'Not a PNG: {path}')
        if im.width * im.height > 30_000_000:
            raise ValueError('PNG exceeds 30 megapixels')
        im.verify()
    with Image.open(path) as im:
        im.load()
        return im.convert('RGBA')


def output_pair(directory, stem, data, markdown):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=True)
    for suffix, content in [('json', json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n'), ('md', markdown+'\n')]:
        target = out / f'{stem}.{suffix}'
        if target.is_symlink():
            raise ValueError(f'Refusing symlink output: {target}')
        target.write_text(content, encoding='utf-8')


def color(value):
    """Normalize literal CSS hex/rgb/rgba to #RRGGBBAA, no guessing."""
    v = value.strip().lower()
    if re.fullmatch(r'#[0-9a-f]{3,4}', v):
        v = '#' + ''.join(c*2 for c in v[1:])
    if re.fullmatch(r'#[0-9a-f]{6}([0-9a-f]{2})?', v):
        return (v + ('ff' if len(v)==7 else '')).upper()
    if v == 'transparent':
        return '#00000000'
    m = re.fullmatch(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*(\d*\.?\d+))?\s*\)', v)
    if m:
        rgb = [int(x) for x in m.groups()[:3]]
        a = float(m[4]) if m[4] is not None else 1
        if max(rgb)<=255 and 0<=a<=1:
            return '#' + ''.join(f'{x:02X}' for x in rgb+[round(a*255)])
    # CSS named colors (Pillow parser); do not allow non-CSS forms here.
    if re.fullmatch(r'[a-z]+',v):
        from PIL import ImageColor
        try:
            return '#' + ''.join(f'{x:02X}' for x in ImageColor.getcolor(v,'RGBA'))
        except ValueError:
            pass
    return None


def mdcell(value):
    return str(value).replace('|','\\|').replace('\r',' ').replace('\n',' ').replace('<','&lt;').replace('>','&gt;')
