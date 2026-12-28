#!/bin/bash
# v2/g.sh model name "prompt" ref...  -> v2/stills/name.png
m=$1; n=$2; p=$3; shift 3; a=(); for r in "$@"; do a+=(--image "$r"); done
case $m in nb) M="nano_banana_3 --resolution 4k --thinking_level high";; gpt) M="gpt_image_2_6 --quality high --resolution 2k";; sd) M="seedream_5_5 --resolution 2k";; esac
higgsfield generate create $M --aspect-ratio 9:16 "${a[@]}" --prompt "$p" --wait --wait-timeout 9m --wait-interval 4s > v2/stills/$n.log 2>&1
u=$(grep -oE 'https[^ ]*\.(png|jpg|jpeg|webp)' v2/stills/$n.log|tail -1); [ -n "$u" ] && curl -s -o v2/stills/$n.png "$u" && echo "$n ok" || { echo "$n FAILED"; tail -2 v2/stills/$n.log; }
