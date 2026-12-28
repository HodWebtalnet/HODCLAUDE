#!/bin/bash
# gen.sh name "prompt" ref...   -> stills/name.png (nano_banana_pro 2k 9:16)
n=$1; p=$2; shift 2; a=(); for r in "$@"; do a+=(--image "$r"); done
higgsfield generate create nano_banana_pro --resolution 2k --aspect-ratio 9:16 "${a[@]}" --prompt "$p" --wait --wait-timeout 9m --wait-interval 4s > stills/$n.log 2>&1
u=$(grep -oE 'https[^ ]*\.(png|jpg|webp)' stills/$n.log|tail -1); [ -n "$u" ] && curl -s -o stills/$n.png "$u" || { echo "$n FAILED"; tail -2 stills/$n.log; }
