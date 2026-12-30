#!/bin/bash
# Build SaltyNX Core 2.1.4 + dump NVN. Chay: wsl -e bash /mnt/c/port/du_an/ff_resonance/lsfg_nvn/build_core.sh
export DEVKITPRO=/opt/devkitpro
cd ~/ffr/salty214/saltysd_core || exit 1
F=source/api/NVN.cpp
sed -i -E 's/([^_a-z])snprintf\(/\1npf_snprintf(/g' $F
grep -q 'nanoprintf.h' $F || sed -i '1i #include "../nanoprintf.h"' $F
echo "npf: $(grep -c npf_snprintf $F)"
make -f Makefile.64.mk -j7 2>&1 | grep -iE 'error' 
ls -l saltynx_core.elf
/opt/devkitpro/devkitA64/bin/aarch64-none-elf-size saltynx_core.elf
mkdir -p /mnt/c/port/du_an/ff_resonance/lsfg_nvn/build
cp saltynx_core.elf /mnt/c/port/du_an/ff_resonance/lsfg_nvn/build/saltynx_core_dump.elf
