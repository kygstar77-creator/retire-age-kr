// LEV-1 제작 담당 12/19: 본편 컴포지션(LEV1) 프레임 여러 장을 번들 한 번으로 — 렌더 관문 전 장면 심사용. cwd = work/video
// node ../research/longform/ep/LEV-1/check/minsize1219/lev1_frames.mjs <outDir> <frame>...   (renderlock으로 돌린다)
// 주의: @remotion 모듈 때문에 work/video 안에 복사해 두고 돌린다(cd work/video && py -3.12 -I ../renderlock.py --wait 120 --label X -- node <복사본> <outDir> <frame>...). 쓴 뒤 지운다.
import {bundle} from '@remotion/bundler';
import {selectComposition, renderStill} from '@remotion/renderer';
import fs from 'fs'; import path from 'path';
const [outDir, ...frames] = process.argv.slice(2);
fs.mkdirSync(outDir, {recursive: true});
const props = JSON.parse(fs.readFileSync('lev1.json', 'utf-8'));
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
try {
  const comp = await selectComposition({serveUrl, id: 'LEV1', inputProps: props});
  for (const fr of frames) {
    const out = path.join(outDir, `f${fr}.jpg`);
    await renderStill({composition: comp, serveUrl, output: out, frame: +fr, inputProps: props, imageFormat: 'jpeg', jpegQuality: 90});
    console.log('저장', out);
  }
} finally { fs.rmSync(serveUrl.replace(/^file:\/\/\/?/, ''), {recursive: true, force: true}); }
