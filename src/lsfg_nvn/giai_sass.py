"""Giai thô ma may Maxwell (chi cac lenh lien quan binding) de so DKSH (deko3d/UAM) voi NVN cua game.
python giai_sass.py dksh <file.dksh>       | python giai_sass.py nvn <file.code> (ma bat dau +0x100)
Ma hoa (theo nouveau gm107 emitter): nhom 4 qword, qword dau la dieu khien lich.
"""
import sys, struct, collections

KINDS = [  # (mask, value, ten, ham lay truong)
    (0xfff80000, 0xc0380000, 'TEX', 'tex'),
    (0xfff80000, 0xdc380000, 'TLD', 'tex'),
    (0xfff80000, 0xc8380000, 'TLD4', 'tex'),
    (0xfff80000, 0xde380000, 'TXD', 'tex'),
    (0xffff0000, 0xdf4a0000, 'TXQ', 'tex'),
    (0xfe000000, 0xd8000000, 'TEXS', 'tex'),
    (0xfe000000, 0xda000000, 'TLDS', 'tex'),
    (0xfe000000, 0xde000000, 'TLD4S?', 'tex'),
    (0xffc00000, 0xeb000000, 'SULD/SUST', 'su'),
    (0xfff00000, 0xef900000, 'LDC', 'ldc'),
]

def instrs(code):
    out = []
    for i in range(0, len(code) - 7, 8):
        if (i // 8) % 4 == 0:
            continue  # tu dieu khien
        out.append((i, struct.unpack_from('<Q', code, i)[0]))
    return out

def phan_tich(code, ten):
    dem = collections.Counter()
    for pos, w in instrs(code):
        hi = w >> 32
        if w == 0:
            continue
        found = False
        for mask, val, nm, kind in KINDS:
            if (hi & mask) == val:
                found = True
                if kind == 'tex':
                    dem[(nm, 'idx=0x%x' % ((w >> 36) & 0x1fff))] += 1
                elif kind == 'su':
                    dem[(nm, 'idx=0x%x b51=%d hi=%08x' % ((w >> 36) & 0x1fff, (w >> 51) & 1, hi & 0xffff0000))] += 1
                elif kind == 'ldc':
                    off = (w >> 20) & 0xffff
                    dem[(nm, 'c[%d][0x%x]' % ((w >> 36) & 0x1f, off))] += 1
                break
        if not found and (hi >> 24) in (0x4c, 0x49, 0x4b, 0x4a, 0x4e, 0x4d, 0x4f):
            buf = (w >> 34) & 0x1f
            off = ((w >> 20) & 0x3fff) << 2
            dem[('cbuf-op', 'c[%d][0x%x]' % (buf, off))] += 1
    print('==', ten)
    for k, v in sorted(dem.items()):
        print('  %-10s %-40s x%d' % (k[0], k[1], v))

if sys.argv[1] == 'dksh':
    for f in sys.argv[2:]:
        b = open(f, 'rb').read()
        magic, hsz, csz, codesz, poff, n = struct.unpack_from('<6I', b, 0)
        for p in range(n):
            ph = struct.unpack_from('<16I', b, poff + 64 * p)
            typ, entry, gprs, cb1o, cb1s, scr = ph[:6]
            bx, by, bz, shm, lpos, lneg, crs, bar = ph[6:14]
            print('%s: type=%d entry=0x%x gprs=%d cb1=(0x%x,0x%x) scratch=%d block=%dx%dx%d shm=%d lpos=%d lneg=%d crs=%d bar=%d' % (
                f.split('/')[-1], typ, entry, gprs, cb1o, cb1s, scr, bx, by, bz, shm, lpos, lneg, crs, bar))
            code = b[csz:csz + codesz]
            phan_tich(code[entry:cb1o if cb1o > entry else len(code)], f.split('/')[-1])
else:
    for f in sys.argv[2:]:
        b = open(f, 'rb').read()
        phan_tich(b[0x100:], f.split('\\')[-1].split('/')[-1])
