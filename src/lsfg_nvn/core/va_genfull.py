import shutil
P = r'C:\port\du_an\ff_resonance\lsfg_nvn\core\LsfgNVN.cpp'
shutil.copy(P, P + '.bak-20261221u')
s = open(P, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a))
    s = s.replace(a, b)
rep('Texture realCopy{};', 'Texture realCopy{}, genFull{};  // genFull: khung sinh full-res (ta so huu), chep vao anh game bang copy thuong')
rep('size_t offs[257];', 'size_t offs[258];')
# 2 vong tao anh: them 1 anh real-size cho genFull
rep('for (uint32_t i = 0; i <= nImg; i++) {\n\t\t\tconst bool real = i == nImg;', 'for (uint32_t i = 0; i <= nImg + 1; i++) {\n\t\t\tconst bool real = i >= nImg;', 2)
rep('if (!nvn.TextureInitialize(real ? &realCopy : &images[i], &tb)) FAIL(10);',
    'if (!nvn.TextureInitialize(i == nImg ? &realCopy : i == nImg + 1 ? &genFull : &images[i], &tb)) FAIL(10);')
rep('nvn.CommandBufferCopyTextureToTexture(&cmdA, &images[genIdx], nullptr, &g, win, nullptr, &full, COPY_LINEAR | COPY_ENGINE_2D);',
    'nvn.CommandBufferCopyTextureToTexture(&cmdA, &images[genIdx], nullptr, &g, &genFull, nullptr, &full, COPY_LINEAR | COPY_ENGINE_2D);\n'
    '\t\t\tnvn.CommandBufferBarrier(&cmdA, BARRIER_ORDER_PRIMITIVES | BARRIER_INVALIDATE_TEXTURE);\n'
    '\t\t\tnvn.CommandBufferCopyTextureToTexture(&cmdA, &genFull, nullptr, &full, win, nullptr, &full, 0);')
rep("if (di >= 0 && (di < (int)nImg || di == 1000)) {", "if (di >= 0 && (di < (int)nImg || di == 1000 || di == 1001)) {")
rep("const Texture* t = di == 1000 ? &realCopy : &images[di];", "const Texture* t = di == 1000 ? &realCopy : di == 1001 ? &genFull : &images[di];")
rep("const int w = di == 1000 ? realW", "const int w = di >= 1000 ? realW")
rep("h = di == 1000 ? realH", "h = di >= 1000 ? realH")
rep("const uint32_t f = di == 1000 ? 0", "const uint32_t f = di >= 1000 ? 0")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
