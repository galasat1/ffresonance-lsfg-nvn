"""Chuyen GLSL LSFG (Cache/GL) sang dang bindless cho NVN.
Texture slot i -> sampler2D(lsfg_th[i].xy); image slot i -> image2D(lsfg_ih[i].xy).
UBO binding 1 'lsfg_h' (std140): lsfg_th[16] (uvec4, buoc 16 B, .x = handle), lsfg_ih[8].
(Khai bao image trong UBO lam UAM segfault; constructor image2D(uvec2) khong can format: SUST.B lay format tu descriptor.)
python glsl_bindless.py <vao.glsl> <ra.glsl>
"""
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
lines = src.split('\n')
assert lines[0].startswith('#version')
defs = []
out = []
nt = ni = 0
for ln in lines[1:]:
    m = re.match(r'\s*layout\(binding = (\d+)\) uniform (sampler\w+) (\w+);', ln)
    if m:
        assert m.group(2) == 'sampler2D', ln
        defs.append('#define %s sampler2D(lsfg_th[%s].xy)' % (m.group(3), m.group(1))); nt += 1; continue
    m = re.match(r'\s*layout\(binding = (\d+), (\w+)\) uniform ((?:\w+ )*)(image\w+) (\w+);', ln)
    if m:
        assert m.group(4) == 'image2D', ln
        assert 'writeonly' in m.group(3), ln
        defs.append('#define %s image2D(lsfg_ih[%s].xy)' % (m.group(5), m.group(1))); ni += 1; continue
    assert 'uniform sampler' not in ln and 'uniform image' not in ln and 'uniform writeonly' not in ln, ln
    out.append(ln)
block = ['layout(binding = 1, std140) uniform lsfg_h', '{', '    uvec4 lsfg_th[16];', '    uvec4 lsfg_ih[8];', '};'] + defs
res = []
done = False
for ln in out:
    res.append(ln)
    if not done and ln.startswith('layout(local_size'):
        res += block; done = True
assert done
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join([lines[0], '#extension GL_ARB_bindless_texture : require'] + res))
print(sys.argv[1].split('/')[-1], 'tex', nt, 'img', ni)
