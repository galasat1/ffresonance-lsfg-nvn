"""Bang truong control NVN (compute) + dac diem ma (BAR, SSY/PBK, LDL/STL) de doan nghia truong."""
import glob, os, struct
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'ctl')
def u(b, o): return struct.unpack_from('<I', b, o)[0]
def feats(code):
    f = set()
    for i in range(0, len(code) - 7, 8):
        if (i // 8) % 4 == 0: continue
        w = struct.unpack_from('<Q', code, i)[0]; hi16 = w >> 48
        if hi16 in (0xf0a8,): f.add('BAR')
        if hi16 in (0xe290,): f.add('SSY')
        if hi16 in (0xe2a0,): f.add('PBK')
        if hi16 in (0xe260,): f.add('CAL')
        if (w >> 52) in (0xef4,): f.add('LDL')
        if (w >> 52) in (0xef5,): f.add('STL')
        if (w >> 52) in (0xef8, 0xef9) and False: pass
        if hi16 in (0xef10, 0xef18): f.add('SHFL')
        if (w >> 52) == 0xef4 or (w >> 52) == 0xef5: pass
        if (w >> 52) in (0xef48 >> 4,): f.add('LDS?')
    return ','.join(sorted(f))
print('id   code  cst gpr  sh710 wg         754  760  764  7f8      7fc      830  feats')
for f in sorted(glob.glob(os.path.join(D, '*_st5.ctl'))):
    b = open(f, 'rb').read(); k = os.path.basename(f)[:3]
    cf = os.path.join(D, k + '_st5.code')
    code = open(cf, 'rb').read()[0x100:0x100 + u(b, 0x6f8)] if os.path.exists(cf) else b''
    print('%s %5x %4x %3d %5x %3dx%dx%d %5x %4x %4x %8x %8x %4x %s' % (k, u(b,0x6f8), u(b,0x6fc), u(b,0x70c), u(b,0x710),
        u(b,0x748), u(b,0x74c), u(b,0x750), u(b,0x754), u(b,0x760), u(b,0x764), u(b,0x7f8), u(b,0x7fc), u(b,0x830), feats(code)))
