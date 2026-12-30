import shutil
P = r'C:\port\du_an\ff_resonance\lsfg_nvn\core\LsfgNVN.cpp'
shutil.copy(P, P + '.bak-20261221v')
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)
# box.pad = che do thu (poke luc chay): 0 binh thuong, 6 = chay LSFG nhung chi hien khung that, 7 = tat han LSFG
rep("\t\tconst Texture* win = a.tex[a.index];\n", "\t\tif (box.pad == 7) return false;\n\t\tconst Texture* win = a.tex[a.index];\n")
rep("\t\tif (gen && genIdx >= 0) {\n\t\t\tconst CopyRegion g", "\t\tif (box.pad == 6) gen = false;\n\t\tif (gen && genIdx >= 0) {\n\t\t\tconst CopyRegion g")
rep("const bool gen = sinceReset > warmup;", "bool gen = sinceReset > warmup;")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
