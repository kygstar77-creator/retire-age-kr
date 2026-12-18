# sn1s_half v3 12/18 (편집 반려: N5 금액 뺌·칸 매달 시작) — v2 render_v2.sh 사본 · 렌더 전 말 관문은 fm_bundle이 돌림
# sn1s_half 12/18 PD 렌더 — md1s_count/render_1218.sh 사본(bundle_lib 틀), renderlock 안에서 부름
set -u
R=C:/Users/강영준/Documents/GitHub/retire-age-kr; D=$R/work/research/cardshorts/sn1s_half; OUT=$R/work/video/out
cd $R/work/video
. $R/work/video/bundle_lib.sh   # 11/22 렌더 끝나면 bundle 지움(public 통째 복사 약 11GB)
B=$(fm_bundle $D src/c1s_index.ts) || { echo BUNDLE_FAIL; exit 1; }
END=$(( $(PYTHONIOENCODING=utf-8 py -3.12 -c "import json;p=json.load(open('sn1s_half.json',encoding='utf-8'));print(sum(s['frames'] for s in p['scenes']))") - 1 ))
LIST="0-$END"
for rg in $LIST; do
  [ -f out/sn1shalfv3_part_$rg.mp4 ] && { echo "skip $rg"; continue; }
  for t in 1 2 3 4 5 6 7 8; do
    npx remotion render $B C1S out/sn1shalfv3_part_$rg.mp4 --props=sn1s_half.json --frames=$rg --pixel-format=yuv420p --concurrency=1 --timeout=120000 --offthreadvideo-cache-size-in-bytes=536870912 --offthreadvideo-video-threads=1 > $D/renderv3_part_${rg}_$t.log 2>&1 && break
    rm -f out/sn1shalfv3_part_$rg.mp4; echo "retry $rg $t"
  done
  [ -f out/sn1shalfv3_part_$rg.mp4 ] || { echo "PART_FAIL $rg"; exit 1; }
  echo "part $rg $(date +%H:%M)"
done
: > out/sn1shalfv3_parts.txt; for rg in $LIST; do echo "file 'sn1shalfv3_part_$rg.mp4'" >> out/sn1shalfv3_parts.txt; done
cd out && $R/work/video/node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe -y -hide_banner -loglevel error -f concat -safe 0 -i sn1shalfv3_parts.txt -c copy sn1s_half_c1_v3.mp4 && echo "CONCAT OK" && fm_bundle_done $B
cd .. && PYTHONIOENCODING=utf-8 py -3.12 $R/work/video/deess.py out/sn1s_half_c1_v3.mp4 out/sn1s_half_c1_v3ds.mp4 --chirp-short > $D/deess_v3.log 2>&1; tail -3 $D/deess_v3.log
echo "SN1SHALF_DONE $(date +%H:%M)"
