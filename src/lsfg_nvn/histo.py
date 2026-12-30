"""Histogram hi16 cua lenh trong cac DKSH (de tim moi dang lenh co cbuf)."""
import sys, struct, collections, glob
cnt = collections.Counter(); cbidx = collections.Counter()
for f in glob.glob(sys.argv[1]):
    b = open(f, 'rb').read()
    magic, hsz, csz, codesz, poff, n = struct.unpack_from('<6I', b, 0)
    code = b[csz:csz + codesz]
    for i in range(0, len(code) - 7, 8):
        if (i // 8) % 4 == 0: continue
        w = struct.unpack_from('<Q', code, i)[0]
        if w == 0: continue
        h = w >> 48
        cnt[h & 0xfff8] += 1
        if (h >> 8) in (0x4c, 0x49, 0x4b, 0x4a, 0x4e, 0x4d, 0x4f, 0x51, 0x53, 0x52):
            cbidx[('%02x' % (h >> 8), (w >> 34) & 0x1f)] += 1
for k, v in sorted(cnt.items()): print('%04x %d' % (k, v), end='  ')
print()
print(sorted(cbidx.items()))
