#!/bin/bash
# Build lsfg_nvn_plan (x86 WSL) + tao plan 960x540 Performance flow 1/4
NS=/mnt/c/port/tools/lsfg/lsfg_switch/third_party/lsfg-deko3d
S=$NS/src
P=/mnt/c/port/du_an/ff_resonance/lsfg_nvn/plan
B=~/ffr/plan; mkdir -p $B/include/lsfg/common
[ -f $B/include/lsfg/common/version.hpp ] || printf '#pragma once\nnamespace lsfg::version {\ninline constexpr const char *spirv_cross_revision = "host";\ninline constexpr const char *uam_revision = "none";\ninline constexpr const char *glsl_version = "450";\n}\n' > $B/include/lsfg/common/version.hpp
g++ -std=c++20 -O1 -w -I$NS/include -I$B/include $P/lsfg_nvn_plan.cpp $S/binding.cpp $S/cache_format.cpp $S/cache_load.cpp \
  $S/cache_store.cpp $S/error.cpp $S/image_graph.cpp $S/layout.cpp $S/schedule.cpp $S/sha256.cpp $S/dksh.cpp $S/shader_set.cpp \
  $S/pe_resources.cpp $S/spirv_module.cpp -o $B/lsfg_nvn_plan || exit 1
$B/lsfg_nvn_plan /mnt/c/port/tools/lsfg/the_sd/config/lsfg/Cache/Deko3D/Performance 960 540 4 1 $P/plan_960x540_perf.bin | head -1
