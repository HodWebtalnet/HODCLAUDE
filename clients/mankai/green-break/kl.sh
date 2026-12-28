#!/bin/bash
# kl.sh name dur start end|- "prompt"  -> clips/name.mp4 (Kling 4.5 1080p)
a=(--start-image $3); [ "$4" != - ] && a+=(--end-image $4)
higgsfield generate create kling_4_5_preview --duration $2 --resolution 1080p --aspect-ratio 9:16 --prompt_mode precision "${a[@]}" --prompt "$5" --wait --wait-timeout 18m --wait-interval 5s > clips/$1.log 2>&1
u=$(grep -oE 'https[^ ]*\.mp4' clips/$1.log|tail -1); [ -n "$u" ] && curl -s -o clips/$1.mp4 "$u" && echo "$1 ok" || { echo "$1 FAILED"; tail -2 clips/$1.log; }
