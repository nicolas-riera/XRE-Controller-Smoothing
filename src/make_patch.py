# usage : python make_patch.py stock.so cave.bin sortie_dir
# cave.bin s'obtient avec build_cave.sh. Écrit les 3 fichiers de patch et la bibliothèque modifiée.
import struct, hashlib, sys, os
src = open(sys.argv[1], 'rb').read(); cave = open(sys.argv[2], 'rb').read(); out = sys.argv[3]
assert hashlib.sha256(src).hexdigest() == '194d9ee295894d8ba0075451a7074b5ba19d660c64d156206d58da3c530eb1e6'
assert len(cave) == 104
b = lambda at, to: struct.pack('<I', 0x14000000 | (((to - at) >> 2) & 0x3ffffff))
patches = {'cave.bin': (0x18a4bc, cave),                      # CurveGenerator::Check, jamais appelée
           'hook_appchange.bin': (0x21bd70, b(0x21bd70, 0x18a4bc)),
           'hook_blend.bin': (0x19d238, b(0x19d238, 0x18a50c))}
d = bytearray(src); os.makedirs(out, exist_ok=True)
for name, (off, data) in patches.items():
    d[off:off + len(data)] = data
    open(os.path.join(out, name), 'wb').write(data)
open(os.path.join(out, 'libcrtracking.patched.so'), 'wb').write(d)
print(hashlib.sha256(d).hexdigest())
