"""Gan LsfgNVN vao SaltyNX Core 2.1.4 (tu ban .goc).
python3 va_core_lsfg.py <saltysd_core/source>"""
import sys, os, shutil
S = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
nvn = os.path.join(S, 'api', 'NVN.cpp')
src = open(nvn + '.goc', encoding='utf-8').read()
def sua(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new)
src = sua(src, '#include "LogoNVN.hpp"\n', '#include "LogoNVN.hpp"\n#include "LsfgNVN.hpp"\n')
src = sua(src, '		if (ret && nvnDevice == mainDevice && !Logo::done) LogoNVN::PrepareEarly(nvnDevice, Logo::Resolve);\n',
          '		if (ret && nvnDevice == mainDevice && !Logo::done) LogoNVN::PrepareEarly(nvnDevice, Logo::Resolve);\n'
          '		if (ret && nvnDevice == mainDevice) LsfgNVN::PrepareEarly(nvnDevice, Logo::Resolve);\n')
old = ('			if (!Logo::done && index >= 0 && index < presentedTextureCount) Logo::Draw(queue, presentedTextures[index], crop);\n'
       '			nvnQueuePresentTexture_0(queue, nvnWindow, index);\n')
new = ('			if (!Logo::done && index >= 0 && index < presentedTextureCount) Logo::Draw(queue, presentedTextures[index], crop);\n'
       '			if (!LsfgNVN::Present(mainDevice, queue, nvnWindow, index, presentedTextures, presentedTextureCount, Logo::Resolve, nvnQueuePresentTexture_0))\n'
       '				nvnQueuePresentTexture_0(queue, nvnWindow, index);\n')
src = sua(src, old, new)
# ghi su kien acquire cua game (4 = WindowAcquire, 5 = QueueAcquire) de doi chieu voi present
src = sua(src, '		Result ret = nvnWindowAcquireTexture_0(nvnWindow, nvnSync, index);\n',
          '		Result ret = nvnWindowAcquireTexture_0(nvnWindow, nvnSync, index);\n		LsfgNVN::Ev(4, index ? *index : -1);\n')
src = sua(src, '		const int ret = nvnQueueAcquireTexture_0(queue, nvnWindow, index);\n',
          '		const int ret = nvnQueueAcquireTexture_0(queue, nvnWindow, index);\n		LsfgNVN::Ev(5, index ? *index : -1);\n')
# TripleBuffer dung vung RAM rieng LSFG xin san (12 MB, du 3 anh 1280x720)
src = sua(src, '				memory = SaltySDCore_GetReservedMemory(&memorySize);\n				if (!memory || memorySize < RESERVED_MEMORY_SIZE) {',
          '				memory = LsfgNVN::TbMemory(&memorySize);\n				if (!memory || memorySize < 0x100000) {')
src = sua(src, 'nvnMemoryPoolBuilderSetStorage_0(poolBuilder, (void*)memory, TEXTURE_MEMORY_SIZE);',
          'nvnMemoryPoolBuilderSetStorage_0(poolBuilder, (void*)memory, memorySize);')
src = sua(src, 'if (!storageSize || stride * WINDOW_TEXTURES > TEXTURE_MEMORY_SIZE) {',
          'if (!storageSize || stride * WINDOW_TEXTURES > memorySize) {')
# present nhanh TripleBuffer: LSFG chep khung sinh/that vao anh cua so cua TB
src = sua(src, '			nvnQueueSubmitCommands_0(queue, 1, &TripleBuffer::copyHandles[index][TripleBuffer::windowIndex]);\n',
          '			if (LsfgNVN::PresentTB(mainDevice, queue, nvnWindow, TripleBuffer::gameTextures[index], TripleBuffer::windowTextures, TripleBuffer::WINDOW_TEXTURES,\n'
          '			                       TripleBuffer::windowIndex, &TripleBuffer::frameSyncs[index], Logo::Resolve, nvnQueuePresentTexture_0)) {\n'
          '				TripleBuffer::frameSyncPending[index] = true;\n'
          '				goto lsfg_tb_xong;\n'
          '			}\n'
          '			nvnQueueSubmitCommands_0(queue, 1, &TripleBuffer::copyHandles[index][TripleBuffer::windowIndex]);\n')
src = sua(src, '			TripleBuffer::gameIndex ^= 1;\n			TripleBuffer::acquired = false;\n		}\n',
          '			lsfg_tb_xong:\n			TripleBuffer::gameIndex ^= 1;\n			TripleBuffer::acquired = false;\n		}\n')
open(nvn, 'w', encoding='utf-8').write(src)
for f in ('LsfgNVN.cpp', 'LsfgNVN.hpp'):
    shutil.copy(os.path.join(here, f), os.path.join(S, 'api', f))
fx = os.path.join(S, 'NX-FPS.cpp')
if not os.path.exists(fx + '.goc'): shutil.copy(fx, fx + '.goc')
s = open(fx + '.goc', encoding='utf-8').read()
s = sua(s, '			u64 buildid = SaltySD_GetBID();\n', '			if (LsfgNVN::LoadAtBoot(titleid) && LsfgNVN::TbMemory(nullptr)) NVN::TripleBuffer::requested = true;\n			u64 buildid = SaltySD_GetBID();\n')
first_inc = s.index('#include')
s = s[:first_inc] + '#include "api/LsfgNVN.hpp"\n' + s[first_inc:]
open(fx, 'w', encoding='utf-8').write(s)
# FPS cho Status Monitor: FPSavg = nhip hien thi (that x2 khi co khung LSFG), FPS giu khung that
fc = os.path.join(S, 'NX-FPS-Common.hpp')
if not os.path.exists(fc + '.goc'): shutil.copy(fc, fc + '.goc')
c = open(fc + '.goc', encoding='utf-8').read()
c = sua(c, '		Shared -> FPSticks[FPStickItr++] = framedelta;\n', '		Shared -> FPSticks[FPStickItr++] = (uint32_t)((float)framedelta / LsfgNVN::DisplayFactor());\n')
fi = c.index('#pragma once') + len('#pragma once\n')
c = c[:fi] + 'namespace LsfgNVN { float DisplayFactor(); }\n' + c[fi:]
open(fc, 'w', encoding='utf-8').write(c)
print('ok')
