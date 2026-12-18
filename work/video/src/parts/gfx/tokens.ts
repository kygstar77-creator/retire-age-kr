// 영상 그래프 토큰 — work/research/design_1218/tokens.md(12/18 사장님 채택 "추천안으로 가자")와 같은 값.
// 바꾸려면 tokens.md부터 고치고 여기를 맞춘다. 카드·그림자·둥근 모서리·알약 막대·회색 트랙은 두지 않는다(gfxgate.py가 막음).
import React from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

export const C = {
  bg: '#ffffff', ink: '#1a1a1a', tx2: '#5c5c5c', tx3: '#8c8c8c', grid: '#e1e1e1', shade: '#f0f0f0',
  acc: '#ff5a00', g1: '#4d4d4d', g2: '#b4b4b4', up: '#f04452', down: '#3182f6',
} as const;
export type Tone = 'acc' | 'g1' | 'g2' | 'ink' | 'up' | 'down';
export const tone = (t?: Tone) => C[t ?? 'g2'];

export const FONT = 'PDV, PD, sans-serif';
export const T = {   // px / 굵기 — tokens.md 2절
  title: [60, 700], sub: [30, 400], labelStrong: [34, 700], valueHl: [48, 800],
  axis: [24, 500], note: [24, 500], source: [22, 400],
  ask: [84, 800], askW: [1560, 952],   // 장 카드 질문(tokens.md 2절 type.ask) · 줄 폭 가로/세로
} as const;

// 견본 전용(12/19 큰 글자 비교 시트) — preview Root의 GfxS 구성만 값을 넣는다. 편 props로는 못 바꾼다(편 Root엔 Provider 없음).
//   titlePx: 제목 글자 크기(기본 T.title 60). noAxis: 눈금 글자·격자를 빼고 0 기준선만. 사장님 결정 전에는 공용 기본값을 바꾸지 않는다.
export type Sz = readonly [number, number];
export const T_EXTRA = {endV: [34, 800], endN: [24, 600], shade: [22, 500], barSub: [26, 500]} as const;   // 부품 안에 박혀 있던 글자 크기(선 끝 이름표·음영 글·막대 sub)
export type TKey = keyof typeof T | keyof typeof T_EXTRA;
//   T: 글자 크기 덮어쓰기 · lo: 제목·부제 자리 덮어쓰기 · fit: fitList 머리 높이·간격 하한(12/19 최소 글자 견본)
export type GfxSampleV = {titlePx?: number; noAxis?: boolean; T?: Partial<Record<TKey, Sz>>; lo?: Partial<Layout>; fit?: FitOpt};
export type FitOpt = {head?: number; minP?: number; bigAt?: number};
export const GfxSample = React.createContext<GfxSampleV>({});
// 부품이 쓰는 글자 크기: 기본은 T·T_EXTRA 그대로, 견본 구성(GfxS)에서만 덮어쓴다
export const useT = (): Record<TKey, Sz> => ({...T, ...T_EXTRA, ...(React.useContext(GfxSample).T ?? {})} as Record<TKey, Sz>);
// 제목 크기에 맞춘 제목·부제 자리(60이면 layout 그대로). gfxgate.title_layout과 같은 식.
export const titleLayout = (lo: Layout, px: number): Layout => {
  const d = px - T.title[0];
  return d === 0 ? lo : {...lo, titleY: lo.titleY + Math.round(d * 0.5), titleLH: Math.round(px * 1.2), subGap: lo.subGap + Math.round(d * 0.45)};
};

export type Orient = 'h' | 'v';   // h = 1920×1080, v = 1080×1920(쇼츠)
export type Rect = {x0: number; x1: number; y0: number; y1: number};
export type Layout = {
  W: number; H: number; L: number; R: number; markY: number; titleY: number; titleLH: number; subGap: number; subLH: number;
  plot: Rect; srcY: number; plotPad?: number;   // 가로판 plot 아래 끝 800: 롱폼 자막 상자(CapLift, 스틸 실측 y 865~960)를 비운다 — x축 글자 바닥 ≈ y1+48 = 848
};
// 가로: build_samples.py 좌표 그대로. 세로: 쇼츠 위 220·아래 420px은 화면 단추·자막 자리라 비운다.
export const layout = (o: Orient = 'h'): Layout => o === 'h'
  ? {W: 1920, H: 1080, L: 120, R: 1800, markY: 92, titleY: 196, titleLH: 72, subGap: 56, subLH: 40, plot: {x0: 120, x1: 1800, y0: 330, y1: 800}, srcY: 1030}
  : {W: 1080, H: 1920, L: 64, R: 1016, markY: 228, titleY: 330, titleLH: 74, subGap: 58, subLH: 40, plot: {x0: 64, x1: 1016, y0: 0, y1: 1380}, srcY: 1470};

// 제목·부제 줄 수에 따라 그래프 위 끝을 내린다(세로는 줄바꿈이 잦다).
export const plotTop = (lo: Layout, titleLines: number, subLines: number) =>
  Math.max(lo.plot.y0, lo.titleY + (titleLines - 1) * lo.titleLH + lo.subGap + (subLines - 1) * lo.subLH + (lo.plotPad ?? 78));

export const lines = (s?: string | string[]) => (s == null ? [] : Array.isArray(s) ? s : [s]);

// 진행 0→1 (멈춤 없이 부드럽게 끝남)
export const prog = (f: number, start: number, dur: number) => {
  const t = Math.min(1, Math.max(0, (f - start) / Math.max(1, dur)));
  return 1 - Math.pow(1 - t, 3);
};

// 글꼴: Pretendard 가변(OFL). 다 받은 뒤 그린다(BD1 useFont과 같은 이유).
export const useGfxFont = () => {
  const [h] = React.useState(() => delayRender('gfx 글꼴'));
  React.useEffect(() => {
    new FontFace('PDV', `url(${staticFile('fonts/PretendardVariable.woff2')})`, {weight: '100 900'}).load()
      .then((x) => { document.fonts.add(x); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); });
  }, [h]);
};

// 줄 수에 맞춘 간격(BarH·List). 글자 크기는 줄이지 않고 간격만 줄인다 — 하한 아래면 넘침(gfxgate가 렌더 전에 막는다).
// 같은 식을 work/gfxgate.py fit_barh·fit_list가 그대로 쓴다. 고치면 둘 다 고칠 것.
export const fitBarH = (n: number, note: boolean, orient: Orient, y0: number, y1: number, sub = true) => {
  // 간격 하한: 이름 34 + sub 26 두 줄이면 84, 이름만이면 64(가로판)
  const top = y0 + 30, base = orient === 'h' ? 190 : 230, minP = orient === 'h' ? (sub ? 84 : 64) : 130, noteH = note ? 92 : 0;
  const need = (p: number) => top + 25 + p * (n - 0.5) + Math.min(96, p / 2) / 2 + Math.min(82, p * 0.43) + noteH;
  let p = base; while (p > minP && need(p) > y1) p -= 1;
  return {top, pitch: p, bh: Math.min(96, Math.round(p / 2)), gap: Math.min(82, p * 0.43), over: need(p) > y1};
};
export const fitList = (n: number, head: boolean, note: boolean, sub: boolean, orient: Orient, y0: number, y1: number, o: FitOpt = {}) => {
  const top = y0 + (head ? (o.head ?? 70) : 20), avail = y1 - top - (note ? 80 : 0);
  const base = orient === 'h' ? (n <= 5 ? 128 : 96) : (n <= 5 ? 176 : 140), minP = o.minP ?? (orient === 'h' ? (sub ? 84 : 60) : 120);
  const p = Math.max(minP, Math.min(base, Math.floor(avail / Math.max(1, n))));
  return {top, pitch: p, big: p >= (o.bigAt ?? (orient === 'h' ? 80 : 150)), over: p * n > avail};
};
