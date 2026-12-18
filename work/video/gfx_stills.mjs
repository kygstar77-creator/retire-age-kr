// gfx 부품 스틸 여러 장을 번들 한 번으로: node gfx_stills.mjs <outDir> <props.json>[:H|V|S][@frame]  (S = 견본 시트용 GfxS: props.sample) ...
//   예) node gfx_stills.mjs ../research/design_1218/gfx_out ../research/design_1218/gfx_a.json:H@89
// 렌더는 renderlock으로: py -3.12 work/renderlock.py --label gfx -- node gfx_stills.mjs ...
import {bundle} from '@remotion/bundler';
import {selectComposition, renderStill} from '@remotion/renderer';
import fs from 'fs'; import path from 'path';
const [outDir, ...items] = process.argv.slice(2);
fs.mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/parts/gfx/preview/entry.ts')});
for (const it of items) {
  const m = it.match(/^(.*?\.json)(?::([HVS]))?(?:@(\d+))?$/);
  const file = m[1], id = 'Gfx' + (m[2] || 'H'), frame = +(m[3] ?? 89);
  const props = JSON.parse(fs.readFileSync(file, 'utf-8'));
  const comp = await selectComposition({serveUrl, id, inputProps: props});
  const out = path.join(outDir, `${path.basename(file, '.json')}_f${frame}.png`);
  await renderStill({composition: comp, serveUrl, output: out, frame, inputProps: props, imageFormat: 'png'});
  console.log('저장', out);
}
// 번들은 public/ 전체(약 3.7GB)를 임시 폴더에 복사한다 — 12/18 디스크 0MB 사고. 끝나면 지운다
fs.rmSync(serveUrl.replace(/^file:\/\/\/?/, ''), {recursive: true, force: true});
