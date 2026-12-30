"""Phase 0: dispatch nao ghi anh nao. python xem_ghi.py plan.bin"""
import struct, sys
b = open(sys.argv[1], 'rb').read()
u = lambda i: struct.unpack_from('<I', b, i * 4)[0]
W, H, nimg, npass, cycle = [u(i) for i in range(2, 7)]
nubo = u(8)
img = [(u(11 + i * 4), u(12 + i * 4), u(13 + i * 4), u(14 + i * 4)) for i in range(nimg)]
p = 11 + nimg * 4
rid = [u(p + i) for i in range(npass)]; p += npass + nubo * 64
nd = u(p); p += 1
for d in range(nd):
    pa, gx, gy, nt, ns, us, ub = [u(p + i) for i in range(7)]
    q = p + 7 + 3 * nt
    sto = [u(q + 2 * i + 1) for i in range(ns)]
    print('d%3d r%d grid %3dx%-3d sto %s' % (d, rid[pa], gx, gy, ' '.join('%d(%dx%d f%d)' % (s, img[s][0], img[s][1], img[s][2]) for s in sto)))
    p = q + 2 * ns
