# ndg1s_2022 렌더 전 정지 화면 5장(PD 12/8) — 같은 bundle, renderlock 안에서
set -u
R=C:/Users/강영준/Documents/GitHub/retire-age-kr; D=$R/work/research/cardshorts/ndg1s_2022
cd $R/work/video; . $R/work/video/bundle_lib.sh
B=$(fm_bundle $D src/c1s_index.ts) || { echo BUNDLE_FAIL; exit 1; }
for fr in 5 160 260 400 560 700 760 900 990; do
  npx remotion still $B C1S $D/eye/still_$fr.png --props=ndg1s_2022.json --frame=$fr --scale=0.5 > $D/still_$fr.log 2>&1 || echo "STILL_FAIL $fr"
done
echo STILLS_DONE
