cd ~/ffr/bl
U=~/shh_lsfg/tools/uam/uam
mk() { # $1 ten, $2 co shared, $3 co barrier, $4 offset x
cat > $1.glsl <<EOF
#version 450
#extension GL_ARB_bindless_texture : require
layout(local_size_x = 16, local_size_y = 16, local_size_z = 1) in;
layout(binding = 3, std140) uniform U3 { uvec4 d[32]; };
#if $2
shared float gs[16][16];
#endif
void main()
{
    uvec2 l = gl_LocalInvocationID.xy;
    float v = float(l.x + l.y) / 32.0;
#if $2
    gs[l.y][l.x] = v;
#endif
#if $3
    barrier();
#endif
#if $2
    v = gs[l.y][l.x];
#endif
    ivec2 p = ivec2(gl_GlobalInvocationID.xy) + ivec2($4, 0);
    imageStore(image2D(d[0].xy), p, vec4(v, 0.5, 1.0, 1.0));
}
EOF
$U -s comp -o $1.dksh $1.glsl > $1.log 2>&1 || { echo "LOI $1"; cat $1.log; }
cp $1.dksh /mnt/c/port/du_an/ff_resonance/lsfg_nvn/build/
}
mk probe0 1 0 0
mk probe1 1 1 200
mk probe2 0 1 400
mk probe3 1 1 600
ls -la probe?.dksh
