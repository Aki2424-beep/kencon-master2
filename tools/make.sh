#!/bin/sh
# Blender アセットの再生成:  PY=python(bpy入り) sh tools/make.sh [tex]
set -e; cd "$(dirname "$0")/.."; PY=${PY:-python3}
[ "$1" = tex ] && $PY tools/blender/textures.py assets/tex
$PY tools/blender/layout.py assets/layout.json; $PY tools/blender/paths.py assets/layout.json; $PY tools/blender/build_assets.py assets
$PY - <<'P'
from PIL import Image; import os
os.makedirs('assets/web',exist_ok=True)
for n,q in(('tex/albedo',88),('tex/normal',90),('ground',80)): Image.open(f'assets/{n}.png').convert('RGB').save('assets/web/'+n.split('/')[-1]+'.webp',quality=q,method=6,use_sharp_yuv=True)
P
