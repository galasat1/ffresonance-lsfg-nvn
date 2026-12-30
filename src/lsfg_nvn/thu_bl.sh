W=~/ffr/bl; cd $W
cat > a.glsl <<'EOF'
#version 450
#extension GL_ARB_bindless_texture : require
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(binding = 1, std140) uniform lsfg_h { uvec4 th[8]; };
layout(binding = 0, rgba8) uniform writeonly image2D lsfg_img0;
void main() {
  vec4 c = textureLod(sampler2D(th[1].xy), vec2(gl_GlobalInvocationID.xy) / vec2(textureSize(sampler2D(th[0].xy), 0)), 0.0);
  imageStore(lsfg_img0, ivec2(gl_GlobalInvocationID.xy), c);
}
EOF
cat > b.glsl <<'EOF'
#version 450
#extension GL_ARB_bindless_texture : require
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(binding = 1, std140) uniform lsfg_h { uvec4 th[8]; };
layout(bindless_image, rgba8) writeonly uniform image2D lsfg_img0;
void main() {
  vec4 c = textureLod(sampler2D(th[1].xy), vec2(0.5), 0.0);
  imageStore(lsfg_img0, ivec2(gl_GlobalInvocationID.xy), c);
}
EOF
cat > c.glsl <<'EOF'
#version 450
#extension GL_ARB_bindless_texture : require
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(binding = 1, std140) uniform lsfg_h { uvec4 th[8]; };
void main() {
  vec4 c = textureLod(sampler2D(th[1].xy), vec2(0.5), 0.0);
  layout(rgba8) writeonly image2D im = layout(rgba8) image2D(th[4].xy);
  imageStore(im, ivec2(gl_GlobalInvocationID.xy), c);
}
EOF
cat > d.glsl <<'EOF'
#version 450
#extension GL_ARB_bindless_texture : require
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(binding = 1, std140) uniform lsfg_h { uvec4 th[8]; };
void main() {
  vec4 c = textureLod(sampler2D(th[1].xy), vec2(0.5), 0.0);
  imageStore(image2D(th[4].xy), ivec2(gl_GlobalInvocationID.xy), c);
}
EOF
for f in a b c d; do ~/shh_lsfg/tools/uam/uam -s comp -o $f.dksh -r $f.raw $f.glsl > $f.log 2>&1; echo "$f exit=$? $(head -c 300 $f.log | tr '\n' ' ')"; done
ls -la *.dksh *.raw 2>/dev/null
