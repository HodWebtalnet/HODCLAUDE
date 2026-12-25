S=/tmp/claude-0/s/864491050138/scratchpad; f=v3/full/s$1
python3 $S/tools/steady.py $f.mp4 $f.wav 2>&1 | grep -E "STEADY|VOICE|conf|Error"; python3 $S/tools/still.py $f.mp4
ffmpeg -v error -y -i $f.mp4 -vf "fps=1.5,scale=130:-1,tile=20x1" -frames:v 1 $S/lab/f$1.jpg
