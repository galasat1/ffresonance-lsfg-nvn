import zlib, struct, sys
for f in sys.argv[1:]:
    b = open(f, 'rb').read(); i = 8; d = b''
    w, h = struct.unpack('>2I', b[16:24])
    while i < len(b):
        n = struct.unpack('>I', b[i:i + 4])[0]
        if b[i + 4:i + 8] == b'IDAT': d += b[i + 8:i + 8 + n]
        i += 12 + n
    r = zlib.decompress(d); st = w * 3 + 1
    regs = {}
    for y in range(h):
        row = r[y * st + 1:(y + 1) * st]
        for x in range(w):
            px = row[x * 3:x * 3 + 3]
            if any(px):
                k = (x // 100, y // 100)
                e = regs.setdefault(k, [x, y, x, y, 0, px])
                e[0] = min(e[0], x); e[1] = min(e[1], y); e[2] = max(e[2], x); e[3] = max(e[3], y); e[4] += 1
    print(f)
    for k, e in sorted(regs.items()): print('  o', k, 'bbox', e[:4], 'n', e[4], 'mau', tuple(e[5]))
