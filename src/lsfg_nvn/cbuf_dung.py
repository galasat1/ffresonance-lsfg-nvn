"""Moi shader compute cua game: cbuf nao duoc doc (cbuf-op + LDC), co TEX.B/SUST khong, kem 7f8/7fc."""
import glob, os, struct
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'ctl')
def u(b, o): return struct.unpack_from('<I', b, o)[0]
for f in sorted(glob.glob(os.path.join(D, '*_st5.ctl'))):
    b = open(f, 'rb').read(); k = os.path.basename(f)[:3]
    cf = os.path.join(D, k + '_st5.code')
    if not os.path.exists(cf): continue
    code = open(cf, 'rb').read()[0x100:0x100 + u(b, 0x6f8)]
    cb = set(); tex = su = 0
    for i in range(0, len(code) - 7, 8):
        if (i // 8) % 4 == 0: continue
        w = struct.unpack_from('<Q', code, i)[0]; hi = w >> 32
        if (hi >> 24) in (0x4c, 0x49, 0x4b, 0x4a, 0x4e, 0x4d, 0x4f): cb.add((w >> 34) & 0x1f)
        if (hi & 0xfff00000) == 0xef900000: cb.add(('L', (w >> 36) & 0x1f))
        if (hi >> 24) in (0xde, 0xdd, 0xdf, 0xc0, 0xc8, 0xdc): tex += 1
        if (hi >> 22) == (0xeb000000 >> 22): su += 1
    print(k, 'cbuf', sorted(cb, key=str), 'tex', tex, 'su', su, '7f8', u(b, 0x7f8), '7fc %x' % u(b, 0x7fc), '830 %x' % u(b, 0x830))
