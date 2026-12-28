#!/bin/bash
# sd.sh name dur start end "prompt" ref  -> 480p Seedance draft
higgsfield generate create seedance_2_5 --mode omni_reference --draft true --resolution 480p --duration $2 --aspect-ratio 9:16 --generate_audio false --start-image $3 --end-image $4 --image $6 --prompt "$5" --wait --wait-timeout 18m --wait-interval 5s > clips/$1.log 2>&1
u=$(grep -oE 'https[^ ]*\.mp4' clips/$1.log|tail -1); [ -n "$u" ] && curl -s -o clips/$1.mp4 "$u" && echo "$1 ok" || { echo "$1 FAILED"; tail -2 clips/$1.log; }
