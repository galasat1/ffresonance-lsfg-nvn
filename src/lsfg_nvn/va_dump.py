"""Va SaltyNX Core 2.1.4 (NVN.cpp): them che do dump shader NVN chi-doc.
Bat bang file sdmc:/SaltySD/flags/nvndump.flag. Ghi vao sdmc:/SaltySD/nvndump/.
Chay trong WSL: python3 va_dump.py ~/ffr/salty214/saltysd_core/source/api/NVN.cpp
"""
import sys, shutil, os
p = sys.argv[1]
src = open(p, encoding='utf-8').read()
if 'namespace Dump' in src:
    print('da va roi'); sys.exit(0)
if not os.path.exists(p + '.goc'):
    shutil.copy(p, p + '.goc')

DUMP = r'''
	namespace Dump {
		int state = 0;
		bool on() {
			if (state == 0) {
				FILE* f = SaltySDCore_fopen("sdmc:/SaltySD/flags/nvndump.flag", "rb");
				state = f ? 1 : -1;
				if (f) { SaltySDCore_fclose(f); SaltySDCore_mkdir("sdmc:/SaltySD/nvndump", 0777); }
			}
			return state == 1;
		}
		struct PB { const void* b; void* mem; size_t size; };
		PB pbs[64]; int npb = 0;
		struct PoolRec { uint64_t gpu; uint8_t* cpu; size_t size; };
		PoolRec pools[1024]; int np = 0;
		uint64_t hashes[8192]; int nh = 0; int idx = 0;
		static bool (*SetShaders_0)(Program* program, int count, const ShaderData* stages) = nullptr;

		void logline(const char* s) {
			FILE* f = SaltySDCore_fopen("sdmc:/SaltySD/nvndump/index.txt", "ab");
			if (f) { SaltySDCore_fwrite(s, 1, strlen(s), f); SaltySDCore_fclose(f); }
		}
		void writefile(const char* name, const void* p, size_t n) {
			char path[128];
			snprintf(path, sizeof(path), "sdmc:/SaltySD/nvndump/%s", name);
			FILE* f = SaltySDCore_fopen(path, "wb");
			if (f) { SaltySDCore_fwrite(p, 1, n, f); SaltySDCore_fclose(f); }
		}
		uint64_t fnv(const uint8_t* p, size_t n) {
			uint64_t h = 1469598103934665603ull;
			for (size_t i = 0; i < n; i++) { h ^= p[i]; h *= 1099511628211ull; }
			return h;
		}
		uint8_t* gpu2cpu(uint64_t a, size_t* rem) {
			for (int i = 0; i < np; i++) {
				if (a >= pools[i].gpu && a < pools[i].gpu + pools[i].size) {
					*rem = pools[i].gpu + pools[i].size - a;
					return pools[i].cpu + (a - pools[i].gpu);
				}
			}
			return nullptr;
		}
		void BuilderSetStorage(const MemoryPoolBuilder* b, void* buf, size_t size) {
			if (on()) {
				int slot = -1;
				for (int i = 0; i < npb; i++) if (pbs[i].b == b) { slot = i; break; }
				if (slot < 0) { slot = npb < 64 ? npb++ : 63; }
				pbs[slot] = {b, buf, size};
			}
			nvnMemoryPoolBuilderSetStorage_0(b, buf, size);
		}
		bool PoolInitialize(const MemoryPool* pool, const MemoryPoolBuilder* b) {
			bool ok = nvnMemoryPoolInitialize_0(pool, b);
			if (ok && on() && np < 1024) {
				for (int i = 0; i < npb; i++) if (pbs[i].b == b) {
					if (!nvnMemoryPoolGetBufferAddress_0) {
						uintptr_t a = nvnDeviceGetProcAddress_0(mainDevice, "nvnMemoryPoolGetBufferAddress");
						memcpy(&nvnMemoryPoolGetBufferAddress_0, &a, sizeof(a));
					}
					if (nvnMemoryPoolGetBufferAddress_0)
						pools[np++] = {(uint64_t)nvnMemoryPoolGetBufferAddress_0(pool), (uint8_t*)pbs[i].mem, pbs[i].size};
					break;
				}
			}
			return ok;
		}
		bool SetShaders(Program* program, int count, const ShaderData* stages) {
			if (on() && stages && count > 0 && count <= 6) {
				for (int s = 0; s < count; s++) {
					const uint8_t* ctl = (const uint8_t*)stages[s].control;
					if (!ctl) continue;
					uint64_t h = fnv(ctl, 0x880);
					bool seen = false;
					for (int i = 0; i < nh; i++) if (hashes[i] == h) { seen = true; break; }
					if (seen || nh >= 8192) continue;
					hashes[nh++] = h;
					uint32_t magic = *(const uint32_t*)ctl;
					uint32_t codeSize = *(const uint32_t*)(ctl + 0x6f8);
					uint32_t stage = *(const uint32_t*)(ctl + 0x714);
					char name[64];
					snprintf(name, sizeof(name), "%04d_ctl.bin", idx);
					writefile(name, ctl, 0x880);
					size_t rem = 0;
					uint8_t* code = gpu2cpu(stages[s].data, &rem);
					size_t want = (size_t)codeSize + 0x100;
					if (code && codeSize > 0 && codeSize < 0x100000) {
						if (want > rem) want = rem;
						snprintf(name, sizeof(name), "%04d_code.bin", idx);
						writefile(name, code, want);
					}
					char line[200];
					snprintf(line, sizeof(line), "%04d magic=%08x stage=%u codesize=%u count=%d slot=%d gpu=%016lx code=%s h=%016lx\n",
						idx, (unsigned)magic, (unsigned)stage, (unsigned)codeSize, count, s, (unsigned long)stages[s].data, code ? "ok" : "khong", (unsigned long)h);
					logline(line);
					idx++;
				}
			}
			return SetShaders_0(program, count, stages);
		}
	}

'''
anchor = '\tstd::array nvn_replacements = {'
assert src.count(anchor) == 1, 'khong thay nvn_replacements'
src = src.replace(anchor, DUMP + anchor)

def sua(old, new):
    global src
    assert src.count(old) == 1, old
    src = src.replace(old, new)

sua('runtime_replace{"nvnMemoryPoolBuilderSetStorage", (uintptr_t*)&nvnMemoryPoolBuilderSetStorage_0}',
    'runtime_replace{"nvnMemoryPoolBuilderSetStorage", (uintptr_t*)&nvnMemoryPoolBuilderSetStorage_0, (void*)Dump::BuilderSetStorage}')
sua('runtime_replace{"nvnMemoryPoolInitialize", (uintptr_t*)&nvnMemoryPoolInitialize_0}',
    'runtime_replace{"nvnMemoryPoolInitialize", (uintptr_t*)&nvnMemoryPoolInitialize_0, (void*)Dump::PoolInitialize}')
sua('runtime_replace{"nvnMemoryPoolGetBufferAddress", (uintptr_t*)&nvnMemoryPoolGetBufferAddress_0}',
    'runtime_replace{"nvnMemoryPoolGetBufferAddress", (uintptr_t*)&nvnMemoryPoolGetBufferAddress_0},\n\t\truntime_replace{"nvnProgramSetShaders", (uintptr_t*)&Dump::SetShaders_0, (void*)Dump::SetShaders}')
open(p, 'w', encoding='utf-8').write(src)
print('da va', p)
