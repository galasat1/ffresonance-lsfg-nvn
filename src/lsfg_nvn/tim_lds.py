import glob, os, struct
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'ctl')
for f in sorted(glob.glob(os.path.join(D, '*_st5.code'))):
    k = os.path.basename(f)[:3]
    c = open(os.path.join(D, k + '_st5.ctl'), 'rb').read()
    cs = struct.unpack_from('<I', c, 0x6f8)[0]
    code = open(f, 'rb').read()[0x100:0x100 + cs]
    n = {'LDS': 0, 'STS': 0, 'BAR': 0, 'ATOMS': 0}
    for i in range(0, len(code) - 7, 8):
        if (i // 8) % 4 == 0: continue
        h = struct.unpack_from('<Q', code, i)[0] >> 48
        if (h & 0xfff8) == 0xef48: n['LDS'] += 1
        if (h & 0xfff8) == 0xef58: n['STS'] += 1
        if (h & 0xfff8) == 0xf0a8: n['BAR'] += 1
        if (h & 0xfff0) == 0xec00: n['ATOMS'] += 1
    if any(n.values()):
        v = lambda o: struct.unpack_from('<I', c, o)[0]
        print(k, n, 'wg %dx%dx%d' % (v(0x748), v(0x74c), v(0x750)), ' '.join('%x=%x' % (o, v(o)) for o in (0x710, 0x754, 0x760, 0x764, 0x768, 0x76c, 0x770, 0x774, 0x780, 0x784, 0x788, 0x78c, 0x790)))
