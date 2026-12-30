import zlib, struct, sys
# diem soc ngang: chenh lech hang ke / chenh lech hang cach 2 (anh sach ~ <1.2, soc > 2)
def doc(f):
    b = open(f, 'rb').read(); i = 8; d = b''
    w, h = struct.unpack('>2I', b[16:24])
    while i < len(b):
        n = struct.unpack('>I', b[i:i + 4])[0]
        if b[i + 4:i + 8] == b'IDAT': d += b[i + 8:i + 8 + n]
        i += 12 + n
    r = zlib.decompress(d); st = w * 3 + 1
    return w, h, [r[y * st + 1:(y + 1) * st] for y in range(h)]
for f in sys.argv[1:]:
    w, h, rows = doc(f)
    out = []
    for by in range(0, h - 3, 60):
        line = ''
        for bx in range(0, w, 80):
            a = c = 1
            for y in range(by, min(by + 60, h - 2), 2):
                r0, r1, r2 = rows[y], rows[y + 1], rows[y + 2]
                for x in range(bx * 3, min(bx + 80, w) * 3, 9):
                    a += abs(r0[x] - r1[x]); c += abs(r0[x] - r2[x])
            s = a / c
            line += ' %4.1f' % s
        out.append(line)
    print(f); print('\n'.join(out))
