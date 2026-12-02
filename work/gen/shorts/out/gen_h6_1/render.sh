set -u
R=C:/Users/강영준/Documents/GitHub/retire-age-kr; D=C:/Users/강영준/Documents/GitHub/retire-age-kr/work/gen/shorts/out/gen_h6_1; N=gen_h6_1
cd $R/work/video
. $R/work/video/bundle_lib.sh
B=$(fm_bundle $D src/c1s_index.ts) || { echo BUNDLE_FAIL; exit 1; }
END=$(( $(PYTHONIOENCODING=utf-8 py -3.12 -c "import json;p=json.load(open('$D/props.json',encoding='utf-8'));print(sum(s['frames'] for s in p['scenes']))") - 1 ))
for t in 1 2 3; do
  npx remotion render $B C1S $D/raw.mp4 --props=$D/props.json --frames=0-$END --pixel-format=yuv420p --concurrency=1 --timeout=120000 --offthreadvideo-cache-size-in-bytes=536870912 --offthreadvideo-video-threads=1 > $D/render_$t.log 2>&1 && break
  rm -f $D/raw.mp4; echo "retry $t"
done
fm_bundle_done $B
[ -f $D/raw.mp4 ] || { echo RENDER_FAIL; exit 1; }
PYTHONIOENCODING=utf-8 py -3.12 $R/work/video/deess.py $D/raw.mp4 $D/$N.mp4 --chirp-short > $D/deess.log 2>&1; tail -3 $D/deess.log
echo RENDER_DONE
