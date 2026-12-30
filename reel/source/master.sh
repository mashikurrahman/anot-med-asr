# joins the rendered parts, adds the sound, writes the 4K and 1080p masters
cd "$(dirname "$0")"; C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 320k -movflags +faststart -r 60"
IN="-v error -y -f concat -i uhd/list.txt -i dot.wav -map 0:v -map 1:a -frames:v 2380"
ffmpeg $IN -vf "setpts=N/60/TB,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv" -c:v libx264 -preset medium -crf 15 -threads 3 $C anot-health-the-dot-4k.mp4 &
ffmpeg $IN -vf "setpts=N/60/TB,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int" -c:v libx264 -preset medium -crf 13 -threads 2 $C anot-health-the-dot-1080p.mp4 & wait; ls -la *.mp4
