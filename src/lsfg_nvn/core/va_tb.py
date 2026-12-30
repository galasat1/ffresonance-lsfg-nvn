"""LSFG + TripleBuffer: game ve vao 2 anh rieng cua no, cua so dung 3 anh cua SaltyNX -> game khong ve de len anh dang hien."""
import shutil
D = r'C:\port\du_an\ff_resonance\lsfg_nvn\core'
P = D + r'\LsfgNVN.cpp'; H = D + r'\LsfgNVN.hpp'
shutil.copy(P, P + '.bak-20261221y'); shutil.copy(H, H + '.bak-20261221y')
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)

# 1. xin them 12 MB cho 3 anh cua so TripleBuffer (1280x720 RGBA8)
rep("\tbool LoadAtBoot(uint64_t titleid) {",
    "\tconstexpr size_t TB_SIZE = 0xC00000;\n\tuintptr_t tbMem = 0;\n\tbool tbUsed = false;  // co present nao qua nhanh TripleBuffer chua\n"
    "\tuintptr_t TbMemory(size_t* size) { if (size) *size = tbMem ? TB_SIZE : 0; return tbMem; }\n\n"
    "\tbool LoadAtBoot(uint64_t titleid) {")
rep("!SaltySDCore_ReserveMemory(blobAligned + WORK_SIZE)", "!SaltySDCore_ReserveMemory(blobAligned + WORK_SIZE + TB_SIZE)")
rep("\t\twork = blob + blobAligned;\n\t\tworkSize = have - blobAligned;",
    "\t\twork = blob + blobAligned;\n\t\tworkSize = have - blobAligned - TB_SIZE;\n\t\ttbMem = ((uintptr_t)work + workSize + 0xFFF) & ~(uintptr_t)0xFFF;\n\t\tworkSize = tbMem - (uintptr_t)work;")

# 2. tham so present: nguon rieng (anh cua game) + anh cua so da acquire + fence cua TripleBuffer
rep("\t\tvoid (*presentOrig)(const Queue*, const Window*, int);\n\t};",
    "\t\tvoid (*presentOrig)(const Queue*, const Window*, int);\n\t\tconst Texture* src = nullptr; const Sync* tbFence = nullptr; bool tb = false;\n\t};")
rep("\t\tconst Texture* win = a.tex[a.index];\n", "\t\tconst Texture* win = a.tb ? a.src : a.tex[a.index];  // nguon khung that\n\t\tconst Texture* genDst = a.tb ? a.tex[a.index] : win;  // TB: a.index = anh cua so game da acquire\n")
rep("bool gen = sinceReset > warmup;", "bool gen = sinceReset > warmup && a.tb;  // khong TB: game ve de len anh dang hien -> khong chen khung")
rep("nvn.CommandBufferCopyTextureToTexture(&cmdA, &genFull, nullptr, &full, win, nullptr, &full, COPY_ENGINE_2D);",
    "nvn.CommandBufferCopyTextureToTexture(&cmdA, &genFull, nullptr, &full, genDst, nullptr, &full, COPY_ENGINE_2D);")
# khong sinh: TB tu chep + present nhu cu
rep("\t\tif (!gen || genIdx < 0) { a.presentOrig(a.queue, a.window, a.index); return true; }",
    "\t\tif (!gen || genIdx < 0) { if (a.tb) return false; a.presentOrig(a.queue, a.window, a.index); return true; }")
# fence TB truoc present cuoi (game doi fence nay truoc khi ve lai vao anh nguon)
rep("\t\tnvn.QueueFenceSync(a.queue, &ourDone[s], 0, 0);\n\t\ta.presentOrig(a.queue, a.window, idx2);",
    "\t\tnvn.QueueFenceSync(a.queue, &ourDone[s], 0, 0);\n\t\tif (a.tbFence) nvn.QueueFenceSync(a.queue, a.tbFence, 0, 0);\n\t\ta.presentOrig(a.queue, a.window, idx2);")

# 3. ham PresentTB
rep("\tbool Present(Device* device, const Queue* q, const Window* window, int index,",
    "\tbool PresentTB(Device* device, const Queue* q, const Window* window, const Texture* gameTex,\n"
    "\t               const Texture* const* windowTextures, int windowTextureCount, int windowIndex, const Sync* tbFence, Resolver resolve,\n"
    "\t               void (*presentOrig)(const Queue*, const Window*, int)) {\n"
    "\t\tif (enabled && !shaderPoolReady && device && box.stage == 0) PrepareEarly(device, resolve);\n"
    "\t\tif (!enabled || !shaderPoolReady || !gameTex || !windowTextures || windowIndex < 0 || windowIndex >= windowTextureCount) return false;\n"
    "\t\ttbUsed = true; box.tbPresents++;\n"
    "\t\tPresentArgs a{device, q, window, windowIndex, windowTextures, windowTextureCount, presentOrig, gameTex, tbFence, true};\n"
    "\t\treturn lsfg_nvn_call_on_stack(trampoline, &a, stack + sizeof(stack)) != 0;\n"
    "\t}\n\n"
    "\tbool Present(Device* device, const Queue* q, const Window* window, int index,")
rep("\t\tuint32_t evn, nTex;", "\t\tuint32_t evn, nTex, tbPresents, tbPad;")
open(P, 'w', encoding='utf-8').write(s)

h = open(H, encoding='utf-8').read()
a = "\tbool Present(NVN::Device* device,"
assert h.count(a) == 1
h = h.replace(a, "\t// Vung RAM cho 3 anh cua so TripleBuffer (0 neu khong co).\n\tuintptr_t TbMemory(size_t* size);\n"
              "\t// Thay cho chep+present cua TripleBuffer. Tra ve false neu khong xu ly (TB tu chep + present).\n"
              "\tbool PresentTB(NVN::Device* device, const NVN::Queue* queue, const NVN::Window* window, const NVN::Texture* gameTex,\n"
              "\t               const NVN::Texture* const* windowTextures, int windowTextureCount, int windowIndex, const NVN::Sync* tbFence, Resolver resolve,\n"
              "\t               void (*presentOrig)(const NVN::Queue*, const NVN::Window*, int));\n" + a)
open(H, 'w', encoding='utf-8').write(h)
print('ok')
