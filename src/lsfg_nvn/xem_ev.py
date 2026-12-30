"""Doc vong su kien present/acquire tu box: python xem_ev.py <log>"""
import sys, re, os, struct, socket, binascii
D = os.path.dirname(os.path.abspath(__file__))
sym = open(os.path.join(D, 'build', 'sym_lsfg.txt')).read()
off_boot = int(re.search(r'([0-9a-f]+) T NVN::BootstrapLoader_1', sym).group(1), 16)
off_box = int(re.search(r'([0-9a-f]+) B LsfgNVN::box', sym).group(1), 16)
log = open(sys.argv[1], errors='replace').read()
box = [int(x, 16) for x in re.findall(r'nvnBootstrapLoader to 0x([0-9a-f]+)', log)][-1] - off_boot + off_box
s = socket.create_connection(('192.168.x.x', 6000), timeout=60)
def line():
    buf = b''
    while not buf.endswith(b'\n'):
        c = s.recv(1 << 20)
        if not c: break
        buf += c
    return buf.strip()
def peek(a, n):
    s.sendall(('peekAbsolute 0x%x %d\r\n' % (a, n)).encode()); return binascii.unhexlify(line())
d = peek(box + 192, 16 + 128 * 4)
evn, ntex, tbp, _ = struct.unpack_from('<4I', d, 0)
ev = struct.unpack_from('<128I', d, 16)
ten = {1: 'GAME present', 2: '  ta acquire', 3: '  ta present', 4: 'GAME WinAcq', 5: 'GAME QueueAcq'}
print('evn', evn, 'so anh cua so', ntex, 'present qua TripleBuffer', tbp)
prev = None
for k in range(max(0, evn - 128), evn):
    v = ev[k & 127]; t = v >> 24; i = (v >> 16) & 0xff; ms = v & 0xffff
    dt = '' if prev is None else '+%d' % ((ms - prev) & 0xffff)
    prev = ms
    print('%-14s %3d  %s' % (ten.get(t, t), i if i != 255 else -1, dt))
