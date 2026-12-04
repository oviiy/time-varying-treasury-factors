#!/bin/bash
# usage: qa.sh deck.pptx prefix
SK=/root/.claude/skills/synced/9001486c-5907-4307-b6c9-e4979fef506b_19f4da9a-dc7d-46cb-99c9-f9cc53e956eb/pptx
mkdir -p qa; rm -f qa/$2-*.png qa/$2grid*.png
python3 $SK/scripts/office/validate.py $1 | tail -1
python3 $SK/scripts/office/soffice.py --headless --convert-to pdf --outdir qa $1 >/dev/null 2>&1
pdftoppm -r 55 -png qa/$(basename $1 .pptx).pdf qa/$2
python3 - $2 <<'P'
import sys,glob; from PIL import Image
pre=sys.argv[1]; fs=sorted(glob.glob(f'qa/{pre}-*.png')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size
for part in range(0,len(ims),6):
    g=Image.new('RGB',(w*2,h*3),'white')
    for i,im in enumerate(ims[part:part+6]): g.paste(im,((i%2)*w,(i//2)*h))
    g.save(f'qa/{pre}grid{part//6}.png')
print(len(ims),'slides')
P
