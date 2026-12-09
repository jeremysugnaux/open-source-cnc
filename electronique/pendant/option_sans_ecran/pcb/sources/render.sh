#!/bin/bash
# rend des PNG du PCB (recadrés)
cd $1
kicad-cli pcb export svg -o top.svg --layers F.Cu,F.SilkS,Edge.Cuts,F.Mask --exclude-drawing-sheet pendant_pcb.kicad_pcb >/dev/null
kicad-cli pcb export svg -o bot.svg --layers B.Cu,B.SilkS,Edge.Cuts --mirror --exclude-drawing-sheet pendant_pcb.kicad_pcb >/dev/null
for f in top bot; do rsvg-convert -w 4200 -b white $f.svg -o $f.png; python3 -c "
from PIL import Image
im=Image.open('$f.png'); bb=Image.eval(im.convert('L'),lambda v:255-v).getbbox(); im=im.crop(bb); im.thumbnail((1500,1500)); im.save('$f.png')"; done
