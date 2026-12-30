"""Liet ke tung lenh (hi16 + truong co the) de doc tay. python liet_ke.py <file.code> [bo_qua=0x100]"""
import sys, struct
b = open(sys.argv[1], 'rb').read()
start = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x100
code = b[start:]
for i in range(0, len(code) - 7, 8):
    if (i // 8) % 4 == 0:
        continue
    w = struct.unpack_from('<Q', code, i)[0]
    if w == 0:
        continue
    hi = w >> 32
    rd = w & 0xff; ra = (w >> 8) & 0xff; rb = (w >> 20) & 0xff
    extra = ''
    if (hi >> 24) in (0x4c, 0x49, 0x4b, 0x4a, 0x4e, 0x4d, 0x4f):
        extra = 'c[%d][0x%x]' % ((w >> 34) & 0x1f, ((w >> 20) & 0x3fff) << 2)
    if (hi & 0xfff00000) == 0xef900000:
        extra = 'LDC c[%d][R%d+0x%x]' % ((w >> 36) & 0x1f, ra, (w >> 20) & 0xffff)
    print('%04x %016x hi16=%04x Rd=%d Ra=%d Rb/f=%d %s' % (i, w, hi >> 16, rd, ra, rb, extra))
    if (hi >> 16) == 0xe30 or w == 0xe30000000007000f:
        break
