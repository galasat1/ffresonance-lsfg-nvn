cd ~/ffr/bl
U=~/shh_lsfg/tools/uam/uam
G=/mnt/c/port/tools/lsfg/the_sd/config/lsfg/Cache/GL/Performance/r354.glsl
HEAD=$(sed -n '1,/^void main/p' $G | head -n -1)
mk() { # $1 ten, $2 than ham main
printf '%s\nvoid main()\n{\n%s\n}\n' "$HEAD" "$2" > $1.raw.glsl
python3 /mnt/c/port/du_an/ff_resonance/lsfg_nvn/glsl_bindless.py $1.raw.glsl $1.glsl > /dev/null
$U -s comp -o $1.dksh $1.glsl > $1.log 2>&1 || { echo "LOI $1"; cat $1.log; }
cp $1.dksh /mnt/c/port/du_an/ff_resonance/lsfg_nvn/build/
}
# v0: chi ghi mau co dinh
mk probe0 '    ivec2 p = ivec2(gl_GlobalInvocationID.xy); if (p.x < 120 && p.y < 60) imageStore(lsfg_img0, p, vec4(1.0, 0.0, 0.0, 1.0));'
# v1: textureSize tex0 + cb
mk probe1 '    ivec2 p = ivec2(gl_GlobalInvocationID.xy); vec2 s = vec2(textureSize(lsfg_tex0, 0)); if (p.x < 120 && p.y < 60) imageStore(lsfg_img0, p + ivec2(200, 0), vec4(s.x / 1000.0, s.y / 1000.0, cb.Timestamp, 1.0));'
# v2: textureLod tex4 (anh vao) va tex1 (f2)
mk probe2 '    ivec2 p = ivec2(gl_GlobalInvocationID.xy); vec2 uv = (vec2(p) + 0.5) / vec2(960.0, 540.0); if (p.x < 120 && p.y < 60) imageStore(lsfg_img0, p + ivec2(400, 0), textureLod(lsfg_tex4, uv * 8.0, 0.0) + abs(textureLod(lsfg_tex1, uv, 0.0)) * 0.0);'
# v3: textureLod tex3 (f2 166) va tex5
mk probe3 '    ivec2 p = ivec2(gl_GlobalInvocationID.xy); vec2 uv = (vec2(p) + 0.5) / vec2(960.0, 540.0); if (p.x < 120 && p.y < 60) imageStore(lsfg_img0, p + ivec2(600, 0), textureLod(lsfg_tex5, uv * 8.0, 0.0) + textureLod(lsfg_tex3, uv, 0.0) * 0.0);'
ls -la probe?.dksh
