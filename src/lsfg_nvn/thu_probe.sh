cd ~/ffr/bl
U=~/shh_lsfg/tools/uam/uam
H='#version 450
#extension GL_ARB_bindless_texture : require
layout(local_size_x = 8, local_size_y = 4, local_size_z = 1) in;
layout(binding = 0, std140) uniform U0 { uvec4 a[32]; };
layout(binding = 1, std140) uniform U1 { uvec4 b[32]; };'
# p1: handle hang so, chi 2 UBO
printf '%s\nvoid main(){ int i=int(gl_GlobalInvocationID.x); uvec4 v=a[i]; imageStore(image2D(uvec2(0x1a9u,0u)), ivec2(i,0), unpackUnorm4x8(v.x)); }\n' "$H" > p1.glsl
# p2: handle tu UBO
printf '%s\nvoid main(){ int i=int(gl_GlobalInvocationID.x); uvec4 v=a[i]; imageStore(image2D(b[0].xy), ivec2(i,0), unpackUnorm4x8(v.x)); }\n' "$H" > p2.glsl
# p3: handle tu UBO, gia tri hang chi so co dinh
printf '%s\nvoid main(){ int i=int(gl_GlobalInvocationID.x); imageStore(image2D(b[0].xy), ivec2(i,0), unpackUnorm4x8(a[3].x)); }\n' "$H" > p3.glsl
for p in p1 p2 p3; do $U -s comp -o $p.dksh -r $p.raw $p.glsl > $p.log 2>&1; echo "$p rc=$? $(head -c 150 $p.log)"; done
