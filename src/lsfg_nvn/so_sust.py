"""So lenh SUST giua ban bound (co format, Cache/Deko3D goc) va ban bindless (khong format) cua cung shader."""
import struct, sys, os
D = os.path.dirname(os.path.abspath(__file__))
def susts(path):
    b = open(path, 'rb').read()
    csz, cs = struct.unpack_from('<2I', b, 8)
    out = []
    for i in range(0, cs, 8):
        if (i // 8) % 4 == 0: continue
        w = struct.unpack_from('<Q', b, csz + i)[0]
        if (w >> 54) == (0xeb000000 >> 22) or (w >> 56) == 0xeb: out.append(w)
    return out
mode = sys.argv[1] if len(sys.argv) > 1 else 'Performance'
idx = open(r'C:\port\tools\lsfg\the_sd\config\lsfg\Cache\GL\%s\index.txt' % mode).read().split()
ids = [int(idx[i]) for i in range(0, len(idx), 5)]
for n, rid in enumerate(ids):
    a = susts(r'C:\port\tools\lsfg\the_sd\config\lsfg\Cache\Deko3D\%s\%02d.dksh' % (mode, n))
    b = susts(os.path.join(D, 'build', 'bl', mode, 'r%d.dksh' % rid))
    print('r%d bound %d bindless %d' % (rid, len(a), len(b)))
    for x, y in list(zip(a, b))[:3]:
        print('   %016x  %016x  xor %016x' % (x, y, x ^ y))
