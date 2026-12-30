import struct, sys
b = open(sys.argv[1], 'rb').read()
u = lambda i: struct.unpack_from('<I', b, i * 4)[0]
W, H, nimg, npass, cycle, warm, nubo, stride, hist = [u(i) for i in range(2, 11)]
p = 11 + nimg * 4
rid = [u(p + i) for i in range(npass)]; p += npass + nubo * 64
want = int(sys.argv[2]) if len(sys.argv) > 2 else 2
for ph in range(cycle):
    nd = u(p); p += 1
    for d in range(nd):
        pa, gx, gy, nt, ns, us, ub = [u(p + i) for i in range(7)]
        q = p + 7
        tex = [(u(q + 3 * i), u(q + 3 * i + 1), u(q + 3 * i + 2)) for i in range(nt)]; q += 3 * nt
        sto = [(u(q + 2 * i), u(q + 2 * i + 1)) for i in range(ns)]; q += 2 * ns
        if any(im == want for _, im in sto) or any(im == want for _, im, _ in tex):
            print('phase %d d%3d r%d grid %dx%d tex %s sto %s ubo %d/%d' % (ph, d, rid[pa], gx, gy, tex, sto, us, ub))
        p = q
