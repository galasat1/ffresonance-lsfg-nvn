#pragma once
#include "NVN.hpp"

// LSFG (Lossless Scaling frame generation) cho game Switch goc dung NVN, chay trong SaltyNX Core.
// Shader LSFG da bien dich san (bindless, UBO NVN 0/1) + ke hoach dispatch dung san tren PC, nap tu the luc game khoi dong.
namespace LsfgNVN {
	typedef void* (*Resolver)(const char* name);

	// Goi tu Core luc khoi dong game (IPC con mo): doc blob, xin RAM. Tra ve true neu bat LSFG.
	bool LoadAtBoot(uint64_t titleid);
	bool Enabled();
	// 2 khi khung vua roi co chen khung LSFG, 1 neu khong (de bao FPS hien thi cho Status Monitor).
	float DisplayFactor();
	void Ev(uint32_t type, int idx);
	// Ngay sau nvnDeviceInitialize: tao memory pool shader o vung dia chi thap.
	void PrepareEarly(NVN::Device* device, Resolver resolve);
	// Thay cho nvnQueuePresentTexture. Tra ve false neu khong xu ly (Core tu present nhu cu).
	// Vung RAM cho 3 anh cua so TripleBuffer (0 neu khong co).
	uintptr_t TbMemory(size_t* size);
	// Thay cho chep+present cua TripleBuffer. Tra ve false neu khong xu ly (TB tu chep + present).
	bool PresentTB(NVN::Device* device, const NVN::Queue* queue, const NVN::Window* window, const NVN::Texture* gameTex,
	               const NVN::Texture* const* windowTextures, int windowTextureCount, int windowIndex, const NVN::Sync* tbFence, Resolver resolve,
	               void (*presentOrig)(const NVN::Queue*, const NVN::Window*, int));
	bool Present(NVN::Device* device, const NVN::Queue* queue, const NVN::Window* window, int index,
	             const NVN::Texture* const* windowTextures, int windowTextureCount, Resolver resolve,
	             void (*presentOrig)(const NVN::Queue*, const NVN::Window*, int));
}
