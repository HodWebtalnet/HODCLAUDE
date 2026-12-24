#!/bin/bash
# finish.sh base.mp4 orig.wav out.mp4 : mouth sync -> skin -> 1080x1920 + all checks
S=/tmp/claude-0/s/864491050138/scratchpad; b=${1%.mp4}; E="conf|Error|done|faces|frames"
python3 $S/tools/lipsync.py $1 $2 ${b}_m.mp4 2>&1 | grep -E "$E"; python3 $S/tools/skin.py ${b}_m.mp4 $1 ${b}_f.mp4 2>&1 | grep -E "$E"
ffmpeg -v error -y -i ${b}_f.mp4 -i $2 -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.3" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart $3
(python3 $S/tools/snet.py $3 - 0 30 2>&1 | grep -E "$E") & (python3 $S/tools/tr.py $3 2>&1 | grep "\[") & python3 $S/tools/still.py $3 & wait
ffmpeg -v error -y -i ${b}_f.mp4 -vf "fps=5,crop=360:360:180:180,scale=150:-1,tile=12x4" -frames:v 1 $S/lab/$(basename $b)_z.jpg; echo ALLDONE
