#!/bin/bash
# fetch_sources.sh <folder with the downloaded originals> : cuts the parts we use (48 kHz, mono, no metadata) into tools/audio/source. Needs ffmpeg.
# Originals: https://bigsoundbank.com/UPLOAD/bwf-en/<number>.wav (CC0) and OpenGameArt "75 CC0 breaking / falling / hit sfx" (CC0). See CREDITS.md.
D=$(dirname "$(realpath "$0")")/source; mkdir -p "$D"
c(){ ffmpeg -v error -y -ss "$3" -t "$4" -i "$1" -map_metadata -1 -fflags +bitexact -ac 1 -ar 48000 -af volume=-3dB -c:a pcm_s16le "$D/$2.wav" & }
B=$1/bsb; O=$1/break75/x
c $B/0015.wav knock 0 5; c $B/2195.wav breath 3.7 16; c $B/1341.wav blaze 0 28.6; c $B/1340.wav ignite 0 2.4; c $B/1127.wav boiler 20 16; c $B/0988.wav crackle 28 26
wait
c $B/0536.wav axe 0 19.5; c $B/0654.wav cough 0 5.8; c $B/1515.wav steps 0 24; c $B/3211.wav creak 0 2.5; c $B/3060.wav floor_a 0 1.9; c $B/3051.wav floor_b 0 1.2; c $B/0518.wav floor_c 0 9
wait
c $B/1797.wav whoosh 0 0.6; c $B/1104.wav coat 0 5
for i in breaking_01 breaking_03 breaking_04 falling_01 falling_02 hit_01 hit_02; do c $O/bfh1_wood_$i.ogg wood_$i 0 2; done
wait
