"""Doc ket qua shader do tu PNG anh 2 (hang y = c[2+y], 128 o 32-bit)."""
import zlib, struct, sys
p = sys.argv[1]
b = open(p, 'rb').read()
w, h = struct.unpack('>2I', b[16:24])
idat = b''; i = 8
while i < len(b):
    n = struct.unpack('>I', b[i:i + 4])[0]; t = b[i + 4:i + 8]
    if t == b'IDAT': idat += b[i + 8:i + 8 + n]
    i += 12 + n
raw = zlib.decompress(idat)
st = w * 3 + 1
for y in range(6):
    row = raw[y * st + 1:(y + 1) * st]
    # PNG chi giu RGB (mat A) -> in 3 byte thap
    vals = ['%06x' % int.from_bytes(row[x * 3:x * 3 + 3][::-1], 'big') for x in range(128)]
    print('c[%d]:' % (2 + y), ' '.join(vals[:24]))
    print('      ...0x100:', ' '.join(vals[64:80]))
