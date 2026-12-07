#!/bin/bash
set -e
cd "$(dirname "$0")"
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf; FR=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf; R=../raw.mp4
T="fontfile=$F:fontcolor=0x004312:box=1:boxcolor=white@0.88:boxborderw=12:text_shaping=1:x=(w-tw)/2"
D="fontfile=$FR:fontsize=13:text_shaping=1:x=(w-tw)/2"
ffmpeg -hide_banner -loglevel error -y -ss 3 -t 1 -i $R -i $R -i $R -framerate 6 -i lines_%02d.png -filter_complex "\
[0:v]trim=start_frame=0:end_frame=1,crop=238:414:130:450,scale=496:864,loop=47:1:0,setpts=N/24/TB,zoompan=z='1+0.0015*on':d=1:s=496x864:fps=24,\
drawtext=$T:textfile=t1a.txt:fontsize=26:y=60,drawtext=$T:textfile=t1b.txt:fontsize=26:y=110,setsar=1,format=yuv420p[a];\
[1:v]trim=0:12.5,setpts=(PTS-STARTPTS)/1.25,crop=iw/1.15:ih/1.15,scale=496:864,fps=24,setsar=1,format=yuv420p,\
drawtext=$T:textfile=t2.txt:fontsize=28:y=50:enable='between(t,0.4,3.2)',drawtext=$T:textfile=t3.txt:fontsize=28:y=50:enable='between(t,3.2,5.3)',\
drawtext=$T:textfile=t4.txt:fontsize=28:y=50:enable='between(t,5.3,6.6)',drawtext=$T:textfile=t5.txt:fontsize=28:y=50:enable='between(t,6.6,10)',\
drawtext=$T:textfile=t6.txt:fontsize=28:y=100:enable='between(t,8.6,10)'[b];\
[2:v]trim=12.5:15,setpts=(PTS-STARTPTS)*1.2,fps=24,trim=end_frame=72,zoompan=z='1.15-0.15*min(on/26\,1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=496x864:fps=24,setsar=1,format=rgba[c0];\
[3:v]fps=24,setpts=PTS+1.15/TB,format=rgba[ln];[c0][ln]overlay=0:0:eof_action=repeat:shortest=0,trim=end_frame=72,\
drawtext=$T:textfile=t7a.txt:fontsize=25:y=40,drawtext=$T:textfile=t7b.txt:fontsize=25:y=88,\
drawtext=$D:textfile=d1.txt:fontcolor=0x333333:box=1:boxcolor=white@0.8:boxborderw=6:y=h-62,\
drawtext=$D:textfile=d2.txt:fontcolor=0x333333:box=1:boxcolor=white@0.8:boxborderw=6:y=h-38,format=yuv420p[c];\
color=c=0x004312:s=496x864:r=24:d=2.5,drawtext=fontfile=$F:textfile=logo.txt:fontsize=64:fontcolor=0xc0f96e:x=(w-tw)/2:y=250,\
drawtext=fontfile=$F:textfile=e1.txt:fontsize=34:fontcolor=white:text_shaping=1:x=(w-tw)/2:y=390,\
drawtext=fontfile=$F:textfile=e2.txt:fontsize=34:fontcolor=0xc0f96e:text_shaping=1:x=(w-tw)/2:y=445,\
drawtext=$D:textfile=d1.txt:fontcolor=white@0.8:y=h-62,drawtext=$D:textfile=d2.txt:fontcolor=white@0.8:y=h-38,fade=t=in:st=0:d=0.4,setsar=1,format=yuv420p[d];\
[a][b][c][d]concat=n=4:v=1:a=0[v];\
aevalsrc='0.55*sin(2*PI*1100*t)*exp(-55*t)+0.35*sin(2*PI*520*t)*exp(-30*t)':d=0.3:s=44100,asplit=8[t1][t2][t3][t4][t5][t6][t7][t8];\
[t1]adelay=2400:all=1[x1];[t2]adelay=5300:all=1[x2];[t3]adelay=7300:all=1[x3];[t4]adelay=8600:all=1[x4];[t5]adelay=9800:all=1[x5];[t6]adelay=10600:all=1[x6];\
[t7]adelay=12300:all=1,volume=0.5[x7];[t8]adelay=15000:all=1,volume=0.6[x8];\
aevalsrc='0.04*sin(2*PI*110*t)*(0.5+0.5*sin(2*PI*2*t))':d=17.5:s=44100[bed];\
[bed][x1][x2][x3][x4][x5][x6][x7][x8]amix=inputs=9:normalize=0,apad,atrim=0:17.5,aformat=channel_layouts=stereo[aout]" \
 -map "[v]" -map "[aout]" -c:v libx264 -crf 20 -preset medium -c:a aac -b:a 128k -movflags +faststart ../mankai-reference-v1.mp4
