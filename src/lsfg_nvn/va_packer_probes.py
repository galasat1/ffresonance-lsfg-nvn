import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dong_goi_blob.py')
t = open(p, encoding='utf-8').read()
s = t.index('# shader do (probe)'); e = t.index('hdr_size = ')
new = '''# shader do (probe0..3): KHONG sua cbuf, them sau cac pass; header pad = so probe
NPROBE = 0
for pi in range(4):
    pp = os.path.join(D, 'build', 'probe%d.dksh' % pi)
    if not os.path.exists(pp): break
    pb = open(pp, 'rb').read()
    magic, hsz, csz, codesz, poff, nprog = struct.unpack_from('<6I', pb, 0)
    ph = struct.unpack_from('<16I', pb, poff)
    pcode = pb[csz:csz + codesz]
    pdata = bytearray(0x100); pdata[:0x30] = tmpl_data
    struct.pack_into('<I', pdata, 0, 0x12345679); struct.pack_into('<I', pdata, 4, len(pcode))
    pdata += pcode; pdata += b'\\0' * ((-len(pdata)) % 0x100)
    pc = bytearray(tmpl)
    for off, v in ((0x6f8, len(pcode)), (0x6fc, 0), (0x700, len(pdata)), (0x704, len(pdata)), (0x708, 0x100), (0x70c, ph[2]),
                   (0x710, ph[9]), (0x760, ph[9]), (0x754, 0), (0x764, int(os.environ.get('LSFG_764', '0')) * ph[13]), (0x7f8, 0), (0x7fc, 0), (0x830, 0)):
        struct.pack_into('<I', pc, off, v)
    struct.pack_into('<3I', pc, 0x748, ph[6], ph[7], ph[8])
    hp = hashlib.sha256(bytes(pcode) + b'probe%d' % pi).digest(); pc[0x778:0x780] = hp[:8]; pc[0x7d0:0x7e8] = hp[8:32]
    shaders.append(bytes(pdata)); ctls.append(bytes(pc)); NPROBE += 1
    print('probe%d block %dx%d shm %d bar %d gpr %d' % (pi, ph[6], ph[7], ph[9], ph[13], ph[2]))

'''
t = t[:s] + new + t[e:]
t = t.replace('hdr_size = 0x20 + 8 * (npass + 1)', 'hdr_size = 0x20 + 8 * (npass + NPROBE)')
t = t.replace('plan_off = ctl_off + 0x880 * (npass + 1)', 'plan_off = ctl_off + 0x880 * (npass + NPROBE)')
t = t.replace('ctl_off, 1))', 'ctl_off, NPROBE))')
open(p, 'w', encoding='utf-8').write(t)
print('ok')
