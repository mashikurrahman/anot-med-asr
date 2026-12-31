# joins the rendered parts, adds the sound, writes the finished files: bash master.sh <render dir> <sound.wav> <wide|vertical> <out dir>
R=$1; A=$2; O=$4; N=anot-health-one-visit-three-notes; C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 320k -movflags +faststart -r 60 -t 49.2"
IN="-v error -y -f concat -i $R/list.txt -i $A -map 0:v -map 1:a -frames:v 2952"; P="setpts=N/60/TB,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
if [ "$3" = wide ]; then
  ffmpeg $IN -vf "$P" -c:v libx264 -preset medium -crf 15 -threads 3 $C $O/$N-4k.mp4 &
  ffmpeg $IN -vf "$P,scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int" -c:v libx264 -preset medium -crf 13 -threads 2 $C $O/$N-1080p.mp4 & wait
else ffmpeg $IN -vf "$P" -c:v libx264 -preset medium -crf 13 $C $O/$N-vertical.mp4; fi
