"""In ma da sua cbuf cua 1 pass trong blob + cac truong control. python xem_pass.py <blob> <pass>"""
import struct, sys, subprocess, os
b = open(sys.argv[1], 'rb').read()
n = int(sys.argv[2])
npass, area, planOff, planSize, ctlOff, npr = struct.unpack_from('<6I', b, 8)
off, size = struct.unpack_from('<2I', b, 0x20 + 8 * n)
areaOff = (0x20 + 8 * (npass + npr) + 0xfff) & ~0xfff
data = b[areaOff + off: areaOff + off + size]
ctl = b[ctlOff + n * 0x880: ctlOff + (n + 1) * 0x880]
v = lambda o: struct.unpack_from('<I', ctl, o)[0]
print('ctl code %x 700 %x 704 %x gpr %d wg %dx%dx%d 754 %x 764 %x' % (v(0x6f8), v(0x700), v(0x704), v(0x70c), v(0x748), v(0x74c), v(0x750), v(0x754), v(0x764)))
print('data hdr', data[:0x18].hex())
open('build/_pass.code', 'wb').write(data)
subprocess.run([sys.executable, 'liet_ke.py', 'build/_pass.code'])
