P = r'C:\port\du_an\ff_resonance\lsfg_nvn\core\LsfgNVN.cpp'
s = open(P, encoding='utf-8').read()
a = 'if (gen && genIdx >= 0) {'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, 'if (gen && genIdx >= 0 && box.pad != 8) {  // 8: hien 2 lan khung that (bo khung sinh)')
open(P, 'w', encoding='utf-8').write(s)
print('ok')
