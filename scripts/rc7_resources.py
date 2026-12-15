"""Verify the typed resource tree even when upstream rewrites XML whitespace."""
import hashlib
import plistlib
import sys
import zlib
from pathlib import Path
from check_combo_jack import check
from rc3 import HEADER, FOOTER

def parse(data):
    return plistlib.loads(HEADER + data.strip() + FOOTER)

def canonical(obj):
    return plistlib.dumps(obj, fmt=plistlib.FMT_BINARY, sort_keys=True)

def audit(path, expected, binary):
    packed = Path(str(path)+'.zlib').read_bytes()
    if not packed or packed not in binary:
        raise ValueError('Missing packed resource in Mach-O: '+str(path))
    ref = canonical(expected)
    for raw in (path.read_bytes(), zlib.decompress(packed)):
        if canonical(parse(raw)) != ref:
            raise ValueError('Typed resource changed: '+str(path))
    print(path.name, 'canonical SHA256', hashlib.sha256(ref).hexdigest(),
          'embedded zlib SHA256', hashlib.sha256(packed).hexdigest())

if __name__ == '__main__':
    original, layout, exe = map(Path, sys.argv[1:])
    platform = layout.with_name('Platforms58.xml')
    before = parse(original.read_bytes())
    paths = parse(platform.read_bytes())
    check(before, paths)
    check(parse(layout.read_bytes()), paths)
    binary = exe.read_bytes()
    audit(layout, before, binary)
    audit(platform, paths, binary)
