// 겹침 검사(2026-10-11 motion, U5): node ovcheck.mjs <컴포지션 ID 예 M1> <props.json> <결과.json> [재는 간격 초=0.5] [첫프레임-끝프레임]
// 편 컴포지션 옆에 OverlapProbe를 붙인 임시 입구(src/_ovprobe.tsx)를 만들어, 간격마다 한 프레임씩 작게(scale 0.25) 렌더하며
// 숫자 글자가 다른 것에 가려진 곳을 모은다. 결과 json: {id, every, checked_frames, hits:[{t, f, num, by, how, x, y, w, h}]}
// lfrender.py가 부른다(렌더 전 관문). 직접 부를 때도 같다.
import {bundle} from '@remotion/bundler';
import {selectComposition, renderFrames} from '@remotion/renderer';
import fs from 'fs'; import path from 'path'; import os from 'os'; import {pathToFileURL} from 'url';
const [id, propsFile, outFile, everyArg, rangeArg] = process.argv.slice(2);
if (!id || !propsFile || !outFile) { console.log('node ovcheck.mjs <ID> <props.json> <out.json> [초=0.5] [a-b]'); process.exit(2); }
const props = JSON.parse(fs.readFileSync(propsFile, 'utf-8'));
const fps = props.fps || 30;
const every = Math.max(1, Math.round(parseFloat(everyArg || '0.5') * fps));
const low = id.toLowerCase();
const entry = path.resolve('src/_ovprobe.tsx');
fs.writeFileSync(entry, `// ovcheck.mjs가 매번 새로 쓰는 임시 입구 — 고치지 않는다
import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {${id}, ${low}Frames} from './${id}';
import {OverlapProbe} from './motion/OverlapProbe';
import p from '../${path.basename(propsFile)}';
const C = ${id} as unknown as React.FC<Record<string, unknown>>;
const W: React.FC<Record<string, unknown>> = (q) => <><C {...q} /><OverlapProbe every={(q.__ovEvery as number) || ${every}} /></>;
registerRoot(() => <Composition id="OV" component={W} durationInFrames={${low}Frames(p as never)} fps={${fps}}
  width={1920} height={1080} defaultProps={p as unknown as Record<string, unknown>}
  calculateMetadata={({props: pp}) => ({durationInFrames: ${low}Frames(pp as never)})} />);
`);
const serveUrl = await bundle({entryPoint: entry});
const comp = await selectComposition({serveUrl, id: 'OV', inputProps: props});
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ovp-'));
const logs = [];
let frameRange = null;
if (rangeArg) { const [a, b] = rangeArg.split('-').map(Number); frameRange = [Math.ceil(a / every) * every, Math.min(b, comp.durationInFrames - 1)]; }   // 탐침은 every의 배수 프레임에서만 잰다
try {
  await renderFrames({
    composition: comp, serveUrl, inputProps: props, outputDir: tmp, imageFormat: 'jpeg', jpegQuality: 30, scale: 0.25,
    everyNthFrame: every, frameRange, timeoutInMilliseconds: 120000, concurrency: Number(process.env.OV_CONC || 2), ...(process.env.OV_CACHE ? {offthreadVideoCacheSizeInBytes: Number(process.env.OV_CACHE)} : {}),   // 11/5 PD: 빈 메모리 0.1~0.4GB면 실사 'No frame found' — OV_CONC=1 OV_CACHE=268435456로 낮춤(렌더 쪽과 같은 값) · 10/19 PD: PC가 바쁠 때 실사 영상 한 프레임 꺼내기가 28초를 넘어 H-2 겹침 검사가 죽음 — 기다림을 2분으로
    onStart: () => {}, onFrameUpdate: () => {},
    onBrowserLog: (l) => { if (l.text.startsWith('OVPROBE ')) logs.push(JSON.parse(l.text.slice(8))); },
  });
  // 12/19 손품 쪽 바뀜(BD-1 프레임 7200): 간격 표본은 10프레임짜리 쪽 바뀜을 건너뛴다 → 손품 장면(sonpum·lsp)의 쪽 바뀜마다
  //   [바뀜-1, 바뀜+2×PAGE_FADE+1]을 한 프레임씩 더 잰다. 쪽 바뀜 프레임은 부품과 같은 식(src/parts/pagefade.ts)으로 구한다. OV_DENSE=0이면 끔.
  if (process.env.OV_DENSE !== '0') {
    const pfTmp = path.join(os.tmpdir(), `pagefade-${process.pid}.mts`); fs.copyFileSync(path.resolve('src/parts/pagefade.ts'), pfTmp);   // node가 타입만 벗겨 읽게 .mts로
    const pf = await import(pathToFileURL(pfTmp).href); fs.rmSync(pfTmp, {force: true});
    const wins = []; let a0 = 0;
    for (const s of props.scenes || []) {
      const st = []; let x = 0; for (const l of s.lines || []) { st.push(x); x += l.frames; }
      const sw = s.kind === 'sonpum' ? pf.sonpumSeg(s.data.d, st, s.frames).slice(1).map((q) => q.a) : s.kind === 'lsp' ? pf.lspPageStarts(s.lines, s.data.pages).slice(1) : [];
      for (const b of sw) if (b > 0 && b < s.frames) wins.push([Math.max(0, a0 + b - 1), Math.min(comp.durationInFrames - 1, a0 + b + 2 * pf.PAGE_FADE + 1)]);
      a0 += s.frames;
    }
    const keep = frameRange ? wins.filter(([a, b]) => b >= frameRange[0] && a <= frameRange[1]) : wins;
    const dProps = {...props, __ovEvery: 1};   // 탐침이 매 프레임 재게(컴포지션 props는 selectComposition에서 정해져 다시 고른다)
    const dComp = keep.length ? await selectComposition({serveUrl, id: 'OV', inputProps: dProps}) : null;
    for (const [a, b] of keep) {
      await renderFrames({
        composition: dComp, serveUrl, inputProps: dProps, outputDir: tmp, imageFormat: 'jpeg', jpegQuality: 30, scale: 0.25,
        frameRange: [a, b], timeoutInMilliseconds: 300000, ...(process.env.GL ? {chromiumOptions: {gl: process.env.GL}} : {}),   // 첫 프레임부터 지도라 지도 불러오기를 처음 렌더 시간 안에 기다린다(12/19 BD-1 120초 넘김) concurrency: Number(process.env.OV_CONC || 2), ...(process.env.OV_CACHE ? {offthreadVideoCacheSizeInBytes: Number(process.env.OV_CACHE)} : {}),
        onStart: () => {}, onFrameUpdate: () => {},
        onBrowserLog: (l) => { if (l.text.startsWith('OVPROBE ')) logs.push(JSON.parse(l.text.slice(8))); },
      });
    }
    if (keep.length) console.log(`손품 쪽 바뀜 ${keep.length}곳을 한 프레임씩 더 잼: ${keep.map(([a, b]) => `${a}-${b}`).join(', ')}`);
  }
} finally {
  // 번들은 public(오디오 수 GB)을 Temp에 통째로 복사한다 — 10/11 12:0x 번들 43개가 C: 476G를 꽉 채웠다. 쓰고 바로 지운다.
  // 12/19 BD-1: 번들 지우기가 EPERM(Windows 파일 잠금)으로 실패하면 겹침 결과를 쓰기 전에 죽어 관문 전체가 '거부'가 됐다.
  //   지우기 실패는 경고만 남기고 넘어간다(남은 번들은 renderlock이 다음 차례에 Temp remotion-* 를 치운다).
  for (const d of [tmp, serveUrl]) {
    try { fs.rmSync(d, {recursive: true, force: true, maxRetries: 5, retryDelay: 500}); }
    catch (e) { console.error(`경고 · 임시 폴더 지우기 실패(${e.code || e.message}) — 겹침 검사는 계속: ${d}`); }
  }
}
const seen = new Set(); const uniq = logs.filter((l) => !seen.has(l.f) && seen.add(l.f));   // 간격 표본과 쪽 바뀜 촘촘 검사가 같은 프레임을 두 번 잴 수 있다
logs.length = 0; logs.push(...uniq);
const hits = [];
for (const l of logs.sort((a, b) => a.f - b.f)) for (const h of (l.hits || [])) hits.push({t: +(l.f / fps).toFixed(2), f: l.f, ...h});
const errs = logs.filter((l) => l.err);
const res = {id, props: path.basename(propsFile), every_frames: every, checked_frames: logs.length, errors: errs.length, hits};
fs.writeFileSync(outFile, JSON.stringify(res, null, 1));
console.log(`겹침 검사 ${id}: 잰 프레임 ${logs.length} · 겹침 ${hits.length}건${errs.length ? ` · 탐침 오류 ${errs.length}` : ''}`);
