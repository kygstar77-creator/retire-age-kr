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
// 12/19 최소 글자(registry B-61, 사장님 "글자는 잘 보이게"): 출처 줄 빼고 전부 54px 이상(휴대폰 세로 393pt 화면의 HIG 최소 11pt). 제목 103.
//   gfxgate MIN_ENFORCE가 54px 미만 토큰·부품에 박힌 숫자를 막는다. 옛 값(12/18): 제목 60·부제 30·이름 34·값 48·눈금 24·주석 24.
export const T = {   // px / 굵기 — tokens.md 2절
  title: [103, 700], sub: [54, 500], labelStrong: [58, 700], valueHl: [72, 800],
  axis: [54, 500], note: [54, 600], source: [22, 400],
  ask: [120, 800], askW: [1680, 952],   // 장 카드 질문(tokens.md 2절 type.ask) · 줄 폭 가로/세로 — 12/19 코디 '장이 바뀌는 순간이 가장 커야': 판 제목 103보다 크게 120(84→120), 가로 줄 폭 1560→1680(L120~R1800, 한 줄 약 14자·최대 2줄)
} as const;

// 견본 전용 — preview Root의 GfxS 구성만 값을 넣는다. 편 props로는 못 바꾼다(편 Root엔 Provider 없음).
//   titlePx: 제목 글자 크기(기본 T.title). noAxis: 눈금 글자·격자를 빼고 0 기준선만.
export type Sz = readonly [number, number];
export const T_EXTRA = {endV: [64, 800], endN: [54, 600], shade: [54, 500], barSub: [54, 500]} as const;   // 선 끝 값·이름, 음영 글·y.note, 막대 sub(옛 34·24·22·26)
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
  plot: Rect; srcY: number; plotPad?: number; capTop?: number;   // capTop: 롱폼 자막 상자 위 끝(gfxgate CAPTION_H[0]) — BarV는 글자 바닥을 여기까지 내려 그래프 칸을 채운다 · 가로판 plot 아래 끝 800: 롱폼 자막 상자(CapLift, 스틸 실측 y 865~960)를 비운다 — x축 글자 바닥 ≈ y1+48 = 848
};
// 가로: build_samples.py 좌표 그대로. 세로: 쇼츠 위 220·아래 420px은 화면 단추·자막 자리라 비운다.
export const layout = (o: Orient = 'h'): Layout => o === 'h'
  // 12/19 제목 103·부제 54(minsize_1219 견본 값): 주황 띠·제목을 32px 올리고(markY 92→60), 제목 줄 124·부제 줄 70, 그래프 칸 위 여백 44
  ? {W: 1920, H: 1080, L: 120, R: 1800, markY: 60, titleY: 186, titleLH: 124, subGap: 88, subLH: 70, plotPad: 44, capTop: 862, plot: {x0: 120, x1: 1800, y0: 330, y1: 800}, srcY: 1030}
  : {W: 1080, H: 1920, L: 64, R: 1016, markY: 228, titleY: 352, titleLH: 124, subGap: 88, subLH: 70, plot: {x0: 64, x1: 1016, y0: 0, y1: 1380}, srcY: 1470};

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
  // 12/19 글자 54px↑: 이름 58 + sub 54 두 줄이면 136, 이름만이면 88. 위 눈금 글자 자리 top +45, note 112(옛 84·64·+30·92)
  const top = y0 + 45, base = orient === 'h' ? 190 : 230, minP = orient === 'h' ? (sub ? 136 : 88) : (sub ? 180 : 130), noteH = note ? 112 : 0;
  const need = (p: number) => top + 25 + p * (n - 0.5) + Math.min(96, p / 2) / 2 + Math.min(82, p * 0.43) + noteH;
  let p = base; while (p > minP && need(p) > y1) p -= 1;
  return {top, pitch: p, bh: Math.min(96, Math.round(p / 2)), gap: Math.min(82, p * 0.43), over: need(p) > y1};
};
export const fitList = (n: number, head: boolean, note: boolean, sub: boolean, orient: Orient, y0: number, y1: number, o: FitOpt = {}) => {
  const top = y0 + (head ? (o.head ?? 84) : 20), avail = y1 - top - (note ? 100 : 0);   // 머리글 54px 한 줄 + 선(옛 70) · note 54px(옛 80)
  const base = orient === 'h' ? (n <= 5 ? 128 : 96) : (n <= 5 ? 176 : 140), minP = o.minP ?? (orient === 'h' ? (sub ? 130 : 74) : (sub ? 170 : 120));   // 이름 58 + sub 54 두 줄 130, 값 58 한 줄 74(= 58×1.28)
  const p = Math.max(minP, Math.min(base, Math.floor(avail / Math.max(1, n))));
  return {top, pitch: p, big: p >= (o.bigAt ?? (orient === 'h' ? 96 : 150)), over: p * n > avail};
};
