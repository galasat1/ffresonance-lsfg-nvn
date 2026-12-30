"""Status Monitor: Shared->FPS = khung that, Shared->FPSavg = nhip hien thi (x2 khi LSFG chen khung) -> overlay ban sua hien "30/60"."""
import shutil
D = r'C:\port\du_an\ff_resonance\lsfg_nvn\core'
P = D + r'\LsfgNVN.cpp'; H = D + r'\LsfgNVN.hpp'
shutil.copy(P, P + '.bak-20261221z'); shutil.copy(H, H + '.bak-20261221z')
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)
rep("\tbool tbUsed = false;", "\tbool tbUsed = false;\n\tbool lastGen = false;  // khung vua roi co chen khung sinh\n\tfloat DisplayFactor() { return lastGen ? 2.0f : 1.0f; }")
rep("\t\tbox.presents++;\n", "\t\tbox.presents++;\n\t\tlastGen = false;\n")
rep("\t\tbox.genPresented++;\n", "\t\tbox.genPresented++;\n\t\tlastGen = true;\n")
open(P, 'w', encoding='utf-8').write(s)
h = open(H, encoding='utf-8').read()
h = h.replace("\tbool Enabled();", "\tbool Enabled();\n\t// 2 khi khung vua roi co chen khung LSFG, 1 neu khong (de bao FPS hien thi cho Status Monitor).\n\tfloat DisplayFactor();", 1)
open(H, 'w', encoding='utf-8').write(h)
print('ok')
