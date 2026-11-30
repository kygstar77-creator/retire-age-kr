# h6s_before 11/30 PD 렌더(국토부 11/30 다시 받기 — 34.30억·8억 5천) — render_1126.sh 사본, renderlock 안에서 부름
set -u
R=C:/Users/강영준/Documents/GitHub/retire-age-kr; D=$R/work/research/cardshorts/h6s_before; OUT=$R/work/video/out
cd $R/work/video
. $R/work/video/bundle_lib.sh   # 11/22 렌더 끝나면 bundle 지움(public 통째 복사 약 11GB)
B=$(fm_bundle $D src/c1s_index.ts) || { echo BUNDLE_FAIL; exit 1; }
END=$(( $(PYTHONIOENCODING=utf-8 py -3.12 -c "import json;p=json.load(open('h6s_before.json',encoding='utf-8'));print(sum(s['frames'] for s in p['scenes']))") - 1 ))
LIST="0-$END"
for rg in $LIST; do
  [ -f out/h6b_part_$rg.mp4 ] && { echo "skip $rg"; continue; }
  for t in 1 2 3 4 5 6 7 8; do
    npx remotion render $B C1S out/h6b_part_$rg.mp4 --props=h6s_before.json --frames=$rg --pixel-format=yuv420p --concurrency=1 --timeout=120000 --offthreadvideo-cache-size-in-bytes=536870912 --offthreadvideo-video-threads=1 > $D/render_part_${rg}_$t.log 2>&1 && break
    rm -f out/h6b_part_$rg.mp4; echo "retry $rg $t"
  done
  [ -f out/h6b_part_$rg.mp4 ] || { echo "PART_FAIL $rg"; exit 1; }
  echo "part $rg $(date +%H:%M)"
done
: > out/h6b_parts.txt; for rg in $LIST; do echo "file 'h6b_part_$rg.mp4'" >> out/h6b_parts.txt; done
cd out && $R/work/video/node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe -y -hide_banner -loglevel error -f concat -safe 0 -i h6b_parts.txt -c copy h6s_before_c1.mp4 && echo "CONCAT OK" && fm_bundle_done $B
cd .. && PYTHONIOENCODING=utf-8 py -3.12 $R/work/video/deess.py out/h6s_before_c1.mp4 out/h6s_before_c1_ds.mp4 --chirp-short > $D/deess_1130.log 2>&1; tail -3 $D/deess_1126.log
echo "H6B_DONE $(date +%H:%M)"
