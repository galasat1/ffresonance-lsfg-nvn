"""Dong goi blob LSFG cho NVN (doc boi SaltyNX Core luc khoi dong game).
- Shader: DKSH bindless (build/bl/<Mode>/r<id>.dksh) -> sua cbuf c[2]->c[3], c[3]->c[4] (UBO NVN 0/1)
  -> data NVN: header 0x30 (magic 0x12345679) + dem den 0x100 + ma; control 0x880 tu mau compute cua game (024).
- Plan: plan/plan_*.bin (lsfg_nvn_plan).
Bo cuc file (little endian):
  0x00 'LNVB' u32 ver=1 u32 nPass u32 shaderAreaSize(can 0x1000) u32 planOff u32 planSize u32 ctlOff u32 pad
  0x20 nPass x {u32 dataOff (trong vung shader), u32 dataSize}
  [can 0x1000] vung shader (dat thang lam memory pool SHADER_CODE)
  [ctlOff] nPass x 0x880 control
  [planOff] plan
python dong_goi_blob.py <Mode> <plan.bin> <ra.bin>
"""
import sys, os, struct, hashlib
D = os.path.dirname(os.path.abspath(__file__))
mode, plan_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
plan = open(plan_path, 'rb').read()
assert plan[:4] == b'LNVP'
nimg, npass = struct.unpack_from('<2I', plan, 16)
ids = struct.unpack_from('<%dI' % npass, plan, 44 + 16 * nimg)
tmpl = open(os.path.join(D, 'build', 'ctl', '024_st5.ctl'), 'rb').read()
tmpl_data = open(os.path.join(D, 'build', 'ctl', '024_st5.code'), 'rb').read()[:0x30]
assert struct.unpack_from('<I', tmpl, 0)[0] == 0x98761234 and struct.unpack_from('<I', tmpl, 0x714)[0] == 5

def patch_cbuf(code):
    code = bytearray(code); n = 0
    for i in range(0, len(code) - 7, 8):
        if (i // 8) % 4 == 0: continue
        w = struct.unpack_from('<Q', code, i)[0]
        top = w >> 56
        if 0x48 <= top <= 0x4f:
            cb = (w >> 34) & 0x1f
            assert cb in (2, 3), 'cbuf la c[%d] o 0x%x' % (cb, i)
            w = (w & ~(0x1f << 34)) | ((cb + 1) << 34); n += 1
        elif (w >> 52) == 0xef9:  # LDC
            raise SystemExit('co LDC, chua ho tro')
        struct.pack_into('<Q', code, i, w)
    return bytes(code), n

shaders = []; ctls = []
for rid in ids:
    b = open(os.path.join(D, 'build', 'bl', mode, 'r%d.dksh' % rid), 'rb').read()
    magic, hsz, csz, codesz, poff, nprog = struct.unpack_from('<6I', b, 0)
    assert magic == 0x48534B44 and nprog == 1
    ph = struct.unpack_from('<16I', b, poff)
    typ, entry, gprs, cb1o, cb1s, scr, bx, by, bz, shm, lpos, lneg, crs, bar = ph[:14]
    assert typ == 5 and entry == 0 and cb1s == 0 and lpos == 0 and lneg == 0, (rid, ph)
    code = b[csz:csz + codesz]
    # cat duoi: ma that ket thuc o lenh EXIT + vong BRA tu than; giu nguyen ca vung code (da can 256)
    code, n = patch_cbuf(code)
    code_size = len(code)
    data = bytearray(0x100)
    data[:0x30] = tmpl_data
    struct.pack_into('<I', data, 0, 0x12345679)
    struct.pack_into('<I', data, 4, code_size)
    data[0x10:0x18] = hashlib.sha256(code).digest()[:8]
    data += code
    data += b'\0' * ((-len(data)) % 0x100)
    c = bytearray(tmpl)
    struct.pack_into('<I', c, 0x6f8, code_size)
    struct.pack_into('<I', c, 0x6fc, 0)
    struct.pack_into('<I', c, 0x700, len(data))
    struct.pack_into('<I', c, 0x704, len(data))
    struct.pack_into('<I', c, 0x708, 0x100)
    struct.pack_into('<I', c, 0x70c, gprs)
    struct.pack_into('<I', c, 0x710, 0)
    struct.pack_into('<I', c, 0x760, 0)
    struct.pack_into('<3I', c, 0x748, bx, by, bz)
    struct.pack_into('<I', c, 0x754, shm)
    struct.pack_into('<I', c, 0x764, 1 if shm else 0)  # nghi: so barrier (shader game co BAR deu = 1)
    struct.pack_into('<I', c, 0x7f8, 0)
    struct.pack_into('<I', c, 0x7fc, 0)
    struct.pack_into('<I', c, 0x830, 0)
    h = hashlib.sha256(bytes(code) + b'lsfg%d' % rid).digest()
    c[0x778:0x780] = h[0:8]
    c[0x7d0:0x7e8] = h[8:32]
    shaders.append(bytes(data)); ctls.append(bytes(c))
    print('r%d: code %d gpr %d block %dx%dx%d shm %d bar %d, sua cbuf %d lenh' % (rid, code_size, gprs, bx, by, bz, shm, bar, n))

# shader do (probe0..3): KHONG sua cbuf, them sau cac pass; header pad = so probe
NPROBE = 0
for pi in range(4):
    pp = os.path.join(D, 'build', 'probe%d.dksh' % pi)
    if not os.path.exists(pp): break
    pb = open(pp, 'rb').read()
    magic, hsz, csz, codesz, poff, nprog = struct.unpack_from('<6I', pb, 0)
    ph = struct.unpack_from('<16I', pb, poff)
    pcode = pb[csz:csz + codesz]
    if os.environ.get('LSFG_PROBE_PATCH') == '1': pcode = patch_cbuf(pcode)[0]
    pdata = bytearray(0x100); pdata[:0x30] = tmpl_data
    struct.pack_into('<I', pdata, 0, 0x12345679); struct.pack_into('<I', pdata, 4, len(pcode))
    pdata += pcode; pdata += b'\0' * ((-len(pdata)) % 0x100)
    pc = bytearray(tmpl)
    for off, v in ((0x6f8, len(pcode)), (0x6fc, 0), (0x700, len(pdata)), (0x704, len(pdata)), (0x708, 0x100), (0x70c, ph[2]),
                   (0x710, 0), (0x760, 0), (0x754, ph[9]), (0x764, 1 if ph[9] else 0), (0x7f8, 0), (0x7fc, 0), (0x830, 0)):
        struct.pack_into('<I', pc, off, v)
    struct.pack_into('<3I', pc, 0x748, ph[6], ph[7], ph[8])
    # ghi de rieng tung probe: LSFG_PROBE_OVR="1:764=1,3:760=0"
    for item in filter(None, os.environ.get('LSFG_PROBE_OVR', '').split(',')):
        idx, kv = item.split(':'); k, v = kv.split('=')
        if int(idx) == pi: struct.pack_into('<I', pc, int(k, 16), int(v, 0))
    hp = hashlib.sha256(bytes(pcode) + b'probe%d' % pi).digest(); pc[0x778:0x780] = hp[:8]; pc[0x7d0:0x7e8] = hp[8:32]
    shaders.append(bytes(pdata)); ctls.append(bytes(pc)); NPROBE += 1
    print('probe%d block %dx%d shm %d bar %d gpr %d' % (pi, ph[6], ph[7], ph[9], ph[13], ph[2]))

hdr_size = 0x20 + 8 * (npass + NPROBE)
area_off = (hdr_size + 0xfff) & ~0xfff
offs = []; area = bytearray()
for s in shaders:
    offs.append((len(area), len(s))); area += s
area += b'\0' * ((-len(area)) % 0x1000)
ctl_off = area_off + len(area)
plan_off = ctl_off + 0x880 * (npass + NPROBE)
out = bytearray(struct.pack('<4s7I', b'LNVB', 1, npass, len(area), plan_off, len(plan), ctl_off, NPROBE))
for o, s in offs: out += struct.pack('<2I', o, s)
out += b'\0' * (area_off - len(out))
out += area
for c in ctls: out += c
out += plan
open(out_path, 'wb').write(out)
print('blob %d B: vung shader %d B, %d pass' % (len(out), len(area), npass))
