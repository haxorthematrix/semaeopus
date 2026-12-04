#!/bin/bash
# render.sh board.kicad_pcb outprefix
set -e
pcb=$1; out=$2
kicad-cli pcb export svg --layers F.Cu,F.Silkscreen,Edge.Cuts,F.Mask --exclude-drawing-sheet --page-size-mode 2 -o $out-top.svg $pcb >/dev/null
kicad-cli pcb export svg --layers B.Cu,B.Silkscreen,Edge.Cuts,B.Mask --mirror --exclude-drawing-sheet --page-size-mode 2 -o $out-bottom.svg $pcb >/dev/null
for s in top bottom; do rsvg-convert -z 12 -b white $out-$s.svg -o $out-$s.png; done
