# md1s_34py 12/8 PD 렌더 — ndx1s_3times/render_1203.sh 사본(bundle_lib 틀), renderlock 안에서 부름
set -u
R=C:/Users/강영준/Documents/GitHub/retire-age-kr; D=$R/work/research/cardshorts/md1s_34py; OUT=$R/work/video/out
cd $R/work/video
. $R/work/video/bundle_lib.sh   # 11/22 렌더 끝나면 bundle 지움(public 통째 복사 약 11GB)
B=$(fm_bundle $D src/c1s_index.ts) || { echo BUNDLE_FAIL; exit 1; }
END=$(( $(PYTHONIOENCODING=utf-8 py -3.12 -c "import json;p=json.load(open('md1s_34py.json',encoding='utf-8'));print(sum(s['frames'] for s in p['scenes']))") - 1 ))
LIST="0-$END"
for rg in $LIST; do
  [ -f out/md1s34py1208a_part_$rg.mp4 ] && { echo "skip $rg"; continue; }
  for t in 1 2 3 4 5 6 7 8; do
    npx remotion render $B C1S out/md1s34py1208a_part_$rg.mp4 --props=md1s_34py.json --frames=$rg --pixel-format=yuv420p --concurrency=1 --timeout=120000 --offthreadvideo-cache-size-in-bytes=536870912 --offthreadvideo-video-threads=1 > $D/render_part_${rg}_$t.log 2>&1 && break
    rm -f out/md1s34py1208a_part_$rg.mp4; echo "retry $rg $t"
  done
  [ -f out/md1s34py1208a_part_$rg.mp4 ] || { echo "PART_FAIL $rg"; exit 1; }
  echo "part $rg $(date +%H:%M)"
done
: > out/md1s34py1208a_parts.txt; for rg in $LIST; do echo "file 'md1s34py1208a_part_$rg.mp4'" >> out/md1s34py1208a_parts.txt; done
cd out && $R/work/video/node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe -y -hide_banner -loglevel error -f concat -safe 0 -i md1s34py1208a_parts.txt -c copy md1s_34py_c1_1208a.mp4 && echo "CONCAT OK" && fm_bundle_done $B
cd .. && PYTHONIOENCODING=utf-8 py -3.12 $R/work/video/deess.py out/md1s_34py_c1_1208a.mp4 out/md1s_34py_c1_ds.mp4 --chirp-short > $D/deess_1208a.log 2>&1; tail -3 $D/deess_1208a.log
echo "MD1S34_DONE $(date +%H:%M)"
