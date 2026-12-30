cd ~/ffr/deko3d
grep -n "DkImageFormat_R8_Unorm\|DkImageFormat_RGBA8_Unorm \|DkImageFormat_RGBA8_Unorm=\|DkImageFormat_RGBA16_Float\|DkImageFormat_None\|DkImageFormat_RGBA8_Unorm,\|DkImageFormat_RGBA8_Unorm =" include/deko3d.h | head
awk '/typedef enum DkImageFormat/,/} DkImageFormat;/' include/deko3d.h | head -50
grep -n "DkImageFlags_" include/deko3d.h | head -20
grep -n "DkBarrier_\|DkInvalidateFlags_" include/deko3d.h | head -20
