import glob, os, struct, collections
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'ctl')
cs = sorted(glob.glob(os.path.join(D, '*_st5.ctl')))
data = {os.path.basename(f)[:3]: open(f, 'rb').read() for f in cs}
print('so compute ctl', len(data))
# cac word u32 khac 0 o it nhat 1 shader
keys = list(data)
words = {}
for off in range(0, 0x880, 4):
    vals = [struct.unpack_from('<I', data[k], off)[0] for k in keys]
    if any(vals):
        words[off] = vals
print('offset | so gia tri khac nhau | vai gia tri')
for off, vals in words.items():
    c = collections.Counter(vals)
    print('%04x %3d  %s' % (off, len(c), ' '.join('%x' % v for v in vals[:12])))
# code header
for k in keys[:6]:
    f = os.path.join(D, k + '_st5.code')
    if os.path.exists(f):
        b = open(f, 'rb').read()
        print(k, 'code', len(b), b[:0x40].hex())
