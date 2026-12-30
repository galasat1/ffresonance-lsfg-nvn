import shutil, subprocess
D = r'C:\port\du_an\ff_resonance\lsfg_nvn\core'
P = D + r'\LsfgNVN.cpp'; H = D + r'\LsfgNVN.hpp'
shutil.copy(P, P + '.bak-20261221x'); shutil.copy(H, H + '.bak-20261221x')
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)
# vong su kien o cuoi Box (offset sau dumpBytes) : evn + ev[128]
rep("\t\tuint32_t dumpW, dumpH, dumpFmt, dumpBytes;\n\t};",
    "\t\tuint32_t dumpW, dumpH, dumpFmt, dumpBytes;\n\t\tuint32_t evn, nTex;\n\t\tuint32_t ev[128];  // (loai<<24)|(chi so<<16)|(tick ms & 0xffff)\n\t};")
rep("\tBox box{};\n", "\tBox box{};\n\tvoid Ev(uint32_t t, int idx) {\n\t\tconst uint32_t ms = (uint32_t)(armGetSystemTick() / 19200);\n\t\tbox.ev[box.evn++ & 127] = (t << 24) | (((uint32_t)idx & 0xff) << 16) | (ms & 0xffff);\n\t}\n")
# loai: 1 game present, 2 ta acquire, 3 ta present, (4 game WindowAcquire, 5 game QueueAcquire: trong NVN.cpp)
rep("\t\tbox.presents++;\n", "\t\tbox.presents++;\n\t\tEv(1, a.index); box.nTex = a.texCount;\n")
rep("\t\tif (nvn.WindowAcquireTexture(a.window, &acqSync, &idx2) != 0 || idx2 < 0 || idx2 >= a.texCount) { box.acquireFail++; return true; }",
    "\t\tif (nvn.WindowAcquireTexture(a.window, &acqSync, &idx2) != 0 || idx2 < 0 || idx2 >= a.texCount) { box.acquireFail++; return true; }\n\t\tEv(2, idx2);")
rep("\t\ta.presentOrig(a.queue, a.window, idx2);\n\t\treturn true;", "\t\ta.presentOrig(a.queue, a.window, idx2);\n\t\tEv(3, idx2);\n\t\treturn true;")
open(P, 'w', encoding='utf-8').write(s)
h = open(H, encoding='utf-8').read()
h = h.replace("\tbool Enabled();", "\tbool Enabled();\n\tvoid Ev(uint32_t type, int idx);")
open(H, 'w', encoding='utf-8').write(h)
print('ok')
