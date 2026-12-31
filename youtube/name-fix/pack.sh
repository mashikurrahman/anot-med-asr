# pack.sh <video> <wav> : same picture, new sound
set -e; R=/home/user/anot-med-asr; K=/tmp/claude-0/s/051638110813/scratchpad/kok; o=$K/mp4/$(basename $1)
ffmpeg -v error -y -i $R/$1 -i $K/w/out/$2.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -map_metadata 0 -movflags +faststart $o
a=$(ffmpeg -v error -i $R/$1 -map 0:v -c copy -f md5 -); b=$(ffmpeg -v error -i $o -map 0:v -c copy -f md5 -); d=$(ffprobe -v error -show_entries stream=codec_type,duration,start_time -of csv=p=0 $o | tr '\n' ' ')
l=$(ffmpeg -nostats -i $o -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 | tr -s ' \n' ' ')
echo "$(basename $1) picture_same=$([ "$a" = "$b" ] && echo yes || echo NO) $d $l"
