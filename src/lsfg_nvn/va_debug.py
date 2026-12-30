import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
if 'Dump::names' in s:
    print('da co'); sys.exit(0)
helper = '''
		int nnames = 0;
		void names(const char* tag, const char* n) {
			if (!on() || nnames > 1500) return;
			nnames++;
			char line[160];
			npf_snprintf(line, sizeof(line), "%s %s\\n", tag, n ? n : "(null)");
			FILE* f = SaltySDCore_fopen("sdmc:/SaltySD/nvndump/names.txt", "ab");
			if (f) { SaltySDCore_fwrite(line, 1, strlen(line), f); SaltySDCore_fclose(f); }
		}
'''
a = '\t\tuint64_t fnv(const uint8_t* p, size_t n) {'
assert s.count(a) == 1
s = s.replace(a, helper + a)
a = '\t\tif (nvnDevice) mainDevice = nvnDevice;\n'
assert s.count(a) == 1
s = s.replace(a, a + '\t\tDump::names("GPA", nvnFunction);\n')
a = '\tuintptr_t BootstrapLoader_1(const char* nvnName) {\n'
assert s.count(a) == 1
s = s.replace(a, a + '\t\tDump::names("BOOT", nvnName);\n')
open(p, 'w', encoding='utf-8').write(s)
print('ok')
