// 여러 장면 프레임을 번들 한 번으로: node stills_scenes.mjs BD1 bd1.json <outDir> 15:0.95 27:0.95 30:0.95  (장면 번호:장면 안 비율)
import {bundle} from '@remotion/bundler';
import {selectComposition, renderStill} from '@remotion/renderer';
import fs from 'fs'; import path from 'path';
const [id, propsFile, outDir, ...items] = process.argv.slice(2);
const props = JSON.parse(fs.readFileSync(propsFile, 'utf-8')); fs.mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
// 지도(MapLibre) 장면은 WebGL이 필요: GL=angle 로 켠다(타일 서버 node scripts/maptiles.mjs serve 도 켜 둘 것)
const chromiumOptions = process.env.GL ? {gl: process.env.GL} : {};
const comp = await selectComposition({serveUrl, id, inputProps: props, chromiumOptions});
for (const it of items) {
  const [si, r] = it.split(':'); let from = 0; props.scenes.slice(0, +si).forEach((s) => from += s.frames); const s = props.scenes[+si];
  const out = path.join(outDir, `${id}_${si}_${Math.round(+r * 100)}.png`);
  await renderStill({composition: comp, serveUrl, output: out, frame: from + Math.floor((s.frames - 1) * +r), inputProps: props, imageFormat: 'png', chromiumOptions, timeoutInMilliseconds: 120000});
  console.log('저장', out);
}
// 번들은 public/ 전체(약 3.7GB)를 임시 폴더에 복사한다 — 12/18 디스크 0MB 사고. 끝나면 지운다
fs.rmSync(serveUrl.replace(/^file:\/\/\/?/, ''), {recursive: true, force: true});
