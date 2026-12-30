"""Do fps that/hien thi tu LsfgNVN::box: doc 2 lan cach N giay. python do_fps.py <core.log> [giay=20]"""
import sys, re, os, struct, socket, binascii, time
D = os.path.dirname(os.path.abspath(__file__))
sym = open(os.path.join(D, 'build', 'sym_lsfg.txt')).read()
off_boot = int(re.search(r'([0-9a-f]+) T NVN::BootstrapLoader_1', sym).group(1), 16)
off_box = int(re.search(r'([0-9a-f]+) B LsfgNVN::box', sym).group(1), 16)
log = open(sys.argv[1], errors='replace').read()
addr = [int(x, 16) for x in re.findall(r'nvnBootstrapLoader to 0x([0-9a-f]+)', log)][-1]
box = addr - off_boot + off_box
sec = float(sys.argv[2]) if len(sys.argv) > 2 else 20
def read():
    s = socket.create_connection(('192.168.x.x', 6000), timeout=30)
    s.sendall(('peekAbsolute 0x%x 136\r\n' % box).encode())
    buf = b''
    while not buf.endswith(b'\n'): buf += s.recv(65536)
    s.close()
    d = binascii.unhexlify(buf.strip())
    return time.time(), struct.unpack_from('<8i', d, 8)
t0, a = read(); time.sleep(sec); t1, b = read()
dt = t1 - t0
real = (b[4] - a[4]) / dt; gen = (b[5] - a[5]) / dt; pres = (b[3] - a[3]) / dt
print('trong %.1f s: khung that %.1f fps, khung sinh %.1f fps -> hien thi %.1f fps | err %d stage %d acquireFail %d' % (dt, real, gen, real + gen, b[1], b[0], b[6]))
