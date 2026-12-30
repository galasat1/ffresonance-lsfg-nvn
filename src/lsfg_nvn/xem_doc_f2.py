import struct, sys
b = open(sys.argv[1], 'rb').read()
u = lambda i: struct.unpack_from('<I', b, i * 4)[0]
nimg, npass, cycle = u(4), u(5), u(6); nubo = u(8)
img = [(u(11 + i * 4), u(12 + i * 4), u(13 + i * 4)) for i in range(nimg)]
p = 11 + nimg * 4; rid = [u(p + i) for i in range(npass)]; p += npass + nubo * 64
nd = u(p); p += 1
for d in range(nd):
    pa, gx, gy, nt, ns = [u(p + i) for i in range(5)]
    tex = [u(p + 7 + 3 * i + 1) for i in range(nt)]
    smp = [u(p + 7 + 3 * i + 2) for i in range(nt)]
    q = p + 7 + 3 * nt
    sto = [u(q + 2 * i + 1) for i in range(ns)]
    if any(img[t][2] == 2 for t in tex):
        print('d%d r%d doc f2 %s sampler %s -> ghi %s' % (d, rid[pa], [t for t in tex if img[t][2] == 2], smp, sto))
    p = q + 2 * ns
