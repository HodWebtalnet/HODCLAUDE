#!/bin/bash
# v2/v.sh model name dur start end|- "prompt" -> v2/clips/name.mp4
m=$1; n=$2; d=$3; s=$4; e=$5; p=$6; a=(--start-image $s); [ "$e" != - ] && a+=(--end-image $e)
case $m in
 kl) A=(kling_4_5_preview --resolution 1080p --prompt_mode precision);;
 wan) A=(wan3_0_prime --resolution 1080p --generate_audio false);;
 sdd) A=(seedance_2_5 --mode omni_reference --draft true --resolution 480p --generate_audio false);;
 sd) A=(seedance_2_5 --mode omni_reference --resolution 1080p --generate_audio false --bitrate_mode high);;
 veo) A=(veo3_1 --variant veo-3-1-preview --quality high);;
esac
higgsfield generate create "${A[@]}" --duration $d --aspect-ratio 9:16 "${a[@]}" --prompt "$p" --wait --wait-timeout 25m --wait-interval 5s > v2/clips/$n.log 2>&1
u=$(grep -oE 'https[^ ]*\.mp4' v2/clips/$n.log|tail -1); [ -n "$u" ] && curl -s -o v2/clips/$n.mp4 "$u" && echo "$n ok" || { echo "$n FAILED"; tail -2 v2/clips/$n.log; }
