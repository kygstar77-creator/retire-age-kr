# ndg1s_2022 막대 장면 정지 화면 1장(PD 12/8, 막대 4줄 고친 뒤) — 같은 bundle을 본 렌더가 이어 씀
set -u
R=C:/Users/강영준/Documents/GitHub/retire-age-kr; D=$R/work/research/cardshorts/ndg1s_2022
cd $R/work/video; . $R/work/video/bundle_lib.sh
B=$(fm_bundle $D src/c1s_index.ts) || { echo BUNDLE_FAIL; exit 1; }
npx remotion still $B C1S $D/eye/still_bars.png --props=ndg1s_2022.json --frame=300 --scale=0.5 > $D/still_bars.log 2>&1 || echo "STILL_FAIL"
echo STILL_DONE
