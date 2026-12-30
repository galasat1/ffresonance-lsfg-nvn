import struct, sys, os, glob
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'ctl')
HASH = set(range(0x778, 0x780)) | set(range(0x7d0, 0x7e8))
fs = sorted(glob.glob(os.path.join(D, '*_st5.ctl')))
data = {os.path.basename(f)[:3]: open(f, 'rb').read() for f in fs}
keys = list(data)
offs = [o for o in range(0, 0x880, 4) if o not in HASH and len({struct.unpack_from('<I', data[k], o)[0] for k in keys}) > 1]
print('cac o thay doi:', ' '.join('%x' % o for o in offs))
for k in keys:
    print(k, ' '.join('%x=%x' % (o, struct.unpack_from('<I', data[k], o)[0]) for o in offs if o not in (0x6f8, 0x700, 0x704)))
