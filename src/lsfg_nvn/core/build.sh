#!/bin/bash
# Build SaltyNX Core 2.1.4 + LSFG NVN. Ra: lsfg_nvn/build/saltynx_core_lsfg.elf + sym_lsfg.txt
export DEVKITPRO=/opt/devkitpro
C=~/ffr/salty214/saltysd_core
H=/mnt/c/port/du_an/ff_resonance/lsfg_nvn
python3 $H/core/va_core_lsfg.py $C/source || exit 1
cd $C
make -f Makefile.64.mk -j7 2>&1 | grep -E "error|Error" | head -40
ls -l saltynx_core.elf
/opt/devkitpro/devkitA64/bin/aarch64-none-elf-size saltynx_core.elf
cp saltynx_core.elf $H/build/saltynx_core_lsfg.elf
cp saltynx_core.dbg $H/build/saltynx_core_lsfg.dbg
/opt/devkitpro/devkitA64/bin/aarch64-none-elf-nm -C saltynx_core.dbg | grep -E "LsfgNVN::box$|NVN::BootstrapLoader_1" | tee $H/build/sym_lsfg.txt
