#!/bin/bash
# Sound design: soft bed, whooshes on ramps/transitions, taps on each landing, chime on logo. Usage: audio.sh out.m4a
set -e
TAP="aevalsrc='0.6*sin(2*PI*1150*t)*exp(-60*t)+0.4*sin(2*PI*480*t)*exp(-28*t)':d=0.35:s=44100"
WH="anoisesrc=d=0.45:c=pink:a=0.5:r=44100,highpass=f=600,lowpass=f=5000,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.15"
CH="aevalsrc='0.25*(sin(2*PI*880*t)+0.6*sin(2*PI*1320*t)+0.4*sin(2*PI*1760*t))*exp(-3.5*t)':d=1.6:s=44100"
BED="aevalsrc='0.05*sin(2*PI*98*t)*(0.6+0.4*sin(2*PI*1.6*t))+0.025*sin(2*PI*147*t)':d=15.4:s=44100,afade=t=in:d=0.6,afade=t=out:st=14.4:d=1"
taps=(2.55 4.0 4.3 5.35 6.8 7.75 8.75); whs=(1.15 2.75 5.6 12.1)
f="$BED[bed];"; n=1; m="[bed]"
for x in "${taps[@]}"; do f+="$TAP,adelay=$(python3 -c "print(int($x*1000))"):all=1[a$n];"; m+="[a$n]"; n=$((n+1)); done
for x in "${whs[@]}"; do f+="$WH,adelay=$(python3 -c "print(int($x*1000))"):all=1[a$n];"; m+="[a$n]"; n=$((n+1)); done
f+="$CH,adelay=12850:all=1[a$n];"; m+="[a$n]"; n=$((n+1))
f+="${m}amix=inputs=$n:normalize=0,alimiter=limit=0.9,apad,atrim=0:15.4,aformat=channel_layouts=stereo[out]"
ffmpeg -hide_banner -loglevel error -y -filter_complex "$f" -map "[out]" -c:a aac -b:a 160k "$1"
