# sn1s_hold 12/9 04시 PD 렌더 — sn1s_27/render_1209c.sh 사본(이름만), renderlock 안에서 부름
set -u
R=C:/Users/강영준/Documents/GitHub/retire-age-kr; D=$R/work/research/cardshorts/sn1s_hold; OUT=$R/work/video/out
cd $R/work/video
. $R/work/video/bundle_lib.sh   # 11/22 렌더 끝나면 bundle 지움(public 통째 복사 약 11GB)
B=$(fm_bundle $D src/c1s_index.ts) || { echo BUNDLE_FAIL; exit 1; }
END=$(( $(PYTHONIOENCODING=utf-8 py -3.12 -c "import json;p=json.load(open('sn1s_hold.json',encoding='utf-8'));print(sum(s['frames'] for s in p['scenes']))") - 1 ))
LIST="0-$END"
for rg in $LIST; do
  [ -f out/sn1shold_1209_part_$rg.mp4 ] && { echo "skip $rg"; continue; }
  for t in 1 2 3 4 5 6 7 8; do
    npx remotion render $B C1S out/sn1shold_1209_part_$rg.mp4 --props=sn1s_hold.json --frames=$rg --pixel-format=yuv420p --concurrency=1 --timeout=120000 --offthreadvideo-cache-size-in-bytes=536870912 --offthreadvideo-video-threads=1 > $D/render1209_part_${rg}_$t.log 2>&1 && break
    rm -f out/sn1shold_1209_part_$rg.mp4; echo "retry $rg $t"
  done
  [ -f out/sn1shold_1209_part_$rg.mp4 ] || { echo "PART_FAIL $rg"; exit 1; }
  echo "part $rg $(date +%H:%M)"
done
: > out/sn1shold_1209_parts.txt; for rg in $LIST; do echo "file 'sn1shold_1209_part_$rg.mp4'" >> out/sn1shold_1209_parts.txt; done
cd out && $R/work/video/node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe -y -hide_banner -loglevel error -f concat -safe 0 -i sn1shold_1209_parts.txt -c copy sn1s_hold_c1_1209.mp4 && echo "CONCAT OK" && fm_bundle_done $B
cd .. && PYTHONIOENCODING=utf-8 py -3.12 $R/work/video/deess.py out/sn1s_hold_c1_1209.mp4 out/sn1s_hold_c1_ds.mp4 --chirp-short > $D/deess_1209.log 2>&1; tail -3 $D/deess_1209.log
echo "SN1SHOLD_DONE $(date +%H:%M)"
