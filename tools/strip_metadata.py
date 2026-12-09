#!/usr/bin/env python3
# Usage: python3 -I tools/strip_metadata.py <file>... (needs Pillow, only to check that the pixels are unchanged)
# Remove text and EXIF/XMP metadata from PNG and JPEG files without touching the image data.
import struct, sys, zlib, hashlib, io
from PIL import Image
PNG_DROP = {b'tEXt', b'iTXt', b'zTXt', b'eXIf', b'tIME'}
def strip_png(b):
    assert b[:8] == b'\x89PNG\r\n\x1a\n'
    out, i = [b[:8]], 8
    while i < len(b):
        n, = struct.unpack('>I', b[i:i+4]); t = b[i+4:i+8]; end = i + 12 + n
        if t not in PNG_DROP: out.append(b[i:end])
        i = end
        if t == b'IEND': break
    return b''.join(out)
def strip_jpeg(b):
    assert b[:2] == b'\xff\xd8'
    out, i = [b[:2]], 2
    while True:
        assert b[i] == 0xff
        m = b[i+1]
        if m == 0xda: out.append(b[i:]); break   # start of scan: the rest is image data
        n, = struct.unpack('>H', b[i+2:i+4]); seg = b[i:i+2+n]
        drop = m == 0xfe or (m == 0xe1)          # COM, APP1 (Exif, XMP)
        if not drop: out.append(seg)
        i += 2 + n
    return b''.join(out)
changed = 0
for p in sys.argv[1:]:
    b = open(p, 'rb').read()
    nb = strip_png(b) if p.endswith('.png') else strip_jpeg(b)
    if nb != b:
        a = Image.open(io.BytesIO(b)).convert('RGB').tobytes(); c = Image.open(io.BytesIO(nb)).convert('RGB').tobytes()
        assert a == c, p
        open(p, 'wb').write(nb); changed += 1
print('changed', changed)
