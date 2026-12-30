import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dong_goi_blob.py')
t = open(p, encoding='utf-8').read()
def sua(old, new):
    global t
    assert t.count(old) == 1, old
    t = t.replace(old, new)
# pass LSFG: 0x754 = shared memory (byte), 0x764 = 1 neu co shared; 0x710/0x760 = local memory (khong dung)
sua("    struct.pack_into('<I', c, 0x710, shm)\n", "    struct.pack_into('<I', c, 0x710, 0)\n")
sua("    struct.pack_into('<I', c, 0x760, shm)\n", "    struct.pack_into('<I', c, 0x760, 0)\n")
sua("    struct.pack_into('<I', c, 0x754, 0)\n", "    struct.pack_into('<I', c, 0x754, shm)\n")
sua("    struct.pack_into('<I', c, 0x764, int(os.environ.get('LSFG_764', '0')) * bar)", "    struct.pack_into('<I', c, 0x764, 1 if shm else 0)")
sua("(0x710, ph[9]), (0x760, ph[9]), (0x754, 0), (0x764, int(os.environ.get('LSFG_764', '0')) * ph[13])",
    "(0x710, 0), (0x760, 0), (0x754, ph[9]), (0x764, 1 if ph[9] else 0)")
open(p, 'w', encoding='utf-8').write(t)
print('ok')
