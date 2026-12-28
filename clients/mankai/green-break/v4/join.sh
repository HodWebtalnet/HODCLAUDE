# people (15.0 s) + table from the first clean powder frame: 24 hovering frames are eased to 36 so the cut lands on the beat; the frame starts close on the glass and slowly settles back
cd "$(dirname "$0")/.."
ffmpeg -v error -y -i v4/clips/people.mp4 -i v4/clips/table.mp4 -filter_complex "
[1]trim=start_frame=36:end_frame=62,setpts=(PTS-STARTPTS)*1.5,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir,trim=end_frame=36,setpts=N/30/TB[a];
[1]trim=start_frame=60,setpts=N/30/TB[b];[a][b]concat=n=2,setpts=N/30/TB,scale=2160:3840:flags=bicubic,
zoompan=z='1+0.13*(1-min(on/150,1)*min(on/150,1)*(3-2*min(on/150,1)))':x='iw/2-iw/zoom/2':y='ih-ih/zoom':d=1:s=1080x1920:fps=30[t];
[0][t]concat=n=2,setpts=N/30/TB,format=yuv420p" -r 30 -c:v libx264 -crf 9 -preset veryfast -g 15 v4/clips/take.mp4
