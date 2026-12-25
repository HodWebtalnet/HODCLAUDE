#!/bin/bash
# seg.sh n start end dur keyframe "acting"  -> v3/full/s<n>.mp4 + checks
S=/tmp/claude-0/s/864491050138/scratchpad; n=$1; d=v3/full
ffmpeg -v error -y -ss $2 -to $3 -i narration.m4a -ar 44100 -c:a pcm_s16le $d/s$n.wav
P="Static handheld phone shot, very slight natural sway, no zoom, no cuts. The man looks into the lens and speaks the provided Hebrew voice recording to the camera, exactly in sync with every syllable: steady natural speaking rhythm, lips close fully on m, b and p, clear jaw movement, mouth closed during pauses. $6 Small natural head movements and blinks. His face stays exactly the same person. Background completely still. Photorealistic real footage."
J=$(higgsfield generate create wan2_7 --start-image v3/$5.png --audio $d/s$n.wav --duration $4 --resolution 1080p --aspect-ratio 9:16 --prompt "$P" 2>&1 | tee $d/s$n.log | grep -oE '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'|head -1); echo "s$n $J"
for i in $(seq 1 240); do j=$(higgsfield generate get $J --json 2>&1); s=$(echo "$j"|grep -oE '"status": "[a-z_]+"'|cut -d'"' -f4); case "$s" in completed|failed|nsfw|cancel*) break;; esac; sleep 10; done; echo "s$n $s $(date -u +%H:%M)"
[ "$s" = completed ] && curl -s -o $d/s$n.mp4 "$(echo "$j"|grep -oE '"result_url": "[^"]+'|cut -d'"' -f4)"
