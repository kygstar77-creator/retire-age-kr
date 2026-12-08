// 시작 달 격자(MonthGrid) — SN-1 '371칸'(2026-12-06 motion). TallyFrame 자식.
// 경쟁: shot_plan #4·#7(표·격자에서 강조가 칸을 옮겨 가며 짚기) · 경쟁은 평균·한 구간 표뿐, 시작 달 전부를 한 그림에 놓은 편 0 → 우리만의 한 장.
// 칸 = 시작 달 하나(가로 1~12월, 세로 해). 칸 값 'N'(앞 지수 더 남음)·'S'(뒤 지수 더 남음)는 props(cells 문자열) — 부품 안에 숫자 없음.
// 박자(steps, 줄 번호 at): draw(칸이 왼쪽 위부터 켜짐) · fill(해마다 한 줄씩 'N' 칸 주황) · find(화살표+물음 한 줄) · only(그 값 칸만 밝게, 나머지 흐리게+덩어리 동그라미) · pair(두 칸 확대 나란히).
// 오른쪽 빈자리 큰 글(big) — 줄마다 하나, count가 있으면 fill 박자에 맞춰 굴러 올라감.
// 반복 방지: seed가 칸 간격·기울기·동그라미 모양을 바꾼다. 5초 넘는 판도 천천히 다가가기(1.00→1.03).
import React from 'react';
import {interpolate, useCurrentFrame, Easing, random} from 'remotion';
import {T, F, CL, HandCircle} from '../parts/fm';

export type GridStep = {at: number; mode: 'draw' | 'light' | 'fill' | 'find' | 'only' | 'pair'; dur?: number; text?: string; val?: 'N' | 'S'; pair?: [number, number]; pairText?: [string, string]; zoom?: number};   // zoom(only): 그 덩어리를 화면 가운데로 확대(12/8 SN-1 c3_s27 '가는 띠라 안 보임')
export type MonthGridProps = {
  seed: string;
  y0: number;                  // 첫 해
  cells: string;               // 'N'|'S' 차례(첫 해 1월부터), 길이 = 칸 수
  monthLabel: string;          // '월' — 위 머리글 1·2·…·12 뒤
  yearEvery: number;           // 왼쪽 해 이름 간격
  blank?: boolean;             // 아직 안 센 칸: 칠 없이 옅은 테두리만(12/6 심사 C: 회색이 두 뜻)
  steps: GridStep[];
  big?: {at: number; text: string; pre?: string | null; accent?: boolean; gray?: boolean; count?: {to: number; from: 'N' | 'S'}; preZ?: number; hero?: boolean}[];   // 12/8: hero = 격자 그려지기 전 화면 가운데 큰 물음(첫 프레임부터), preZ = 윗줄 크기
  yz?: number;                 // 해·월 머리글 크기(기본 26) — 12/8 SN-1 c5_grids '연도 글자 작음'
  soft?: boolean;              // 'N' 칸 주황을 옅게(답 하나만 주황) — 12/8 c5_grids '주황이 바탕색처럼'
  beats: number[];
  // 12/7 SN-1 5장 two_grids: 격자 두 장 나란히(왼쪽 지금 칸 그대로, 오른쪽은 twin.cells로 새로 칠해짐). 이름 두 개는 위 큰 글.
  twin?: {labels: [string, string]; cells: string; at: number; dur?: number; mid?: {pre: string; text: string; at: number}};   // 12/8 mid: 두 격자 사이 큰 답(대본 자막 글자)
  // 12/7 SN-1 7장 trap2: 시작 달 칸을 배수 막대로 줄 세움(작은 → 큰), 가운데 하나만 주황 + 값·말. vals는 이미 정렬된 배수, 막대 높이는 로그.
  sorted?: {vals: number[]; win?: string; mid: number; midText: string; note: string; base: string; atMid: number; atNote: number; ends?: [string, string]; cap?: number};   // 12/8 cap: 그 배수 위 막대는 잘라 물결 표시(c7_trap2 '막대가 납작한 띠')   // win: 막대마다 'S'면 짙은 회색(뒤 지수가 더 남음)
};

const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});

export const MonthGrid: React.FC<MonthGridProps> = (p) => {
  const f = useCurrentFrame();
  if (p.sorted) {
    const so = p.sorted, B = p.beats, n = so.vals.length; const aM = (B[so.atMid] ?? 1e9) + 50, aN = B[so.atNote] ?? 1e9;
    const cap = so.cap, L = 170, R = 1750, base = cap ? 840 : 800, top = 300, w = (R - L) / n, hi = cap ?? Math.max(...so.vals);
    const y1 = (v: number) => base - Math.min(v, hi) / hi * (base - top);   // 12/8 cap 있으면 cap 위는 잘림(물결), 눈금은 그대로 선형   // 12/7 눈금은 그대로(로그면 21배 꼬리가 눌려 '한 칸' 뜻이 약함)
    const yOne = y1(1); const grow = g(f, 6, 70, io); const dim = g(f, aM, 16, io); const nt = g(f, aN, 14);
    const mx = L + so.mid * w + w / 2, my = y1(so.vals[so.mid]);
    // U5: 처음 1.00→1.03, 가운데 막대가 켜지면 그 막대 쪽으로 1.12까지 다가감
    const zoom = interpolate(f, [0, (B[B.length - 1] ?? 0) + 160], [1, 1.03], CL) + (cap ? 0.07 : 0.12) * g(f, aM, 120, io);
    return <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${zoom})`, transformOrigin: `${mx}px ${base - 120}px`}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        {so.vals.map((v, k) => { const on = g(f, 6 + (k / n) * 70, 8); const y = base - (base - y1(v)) * on; const isM = k === so.mid;
          return <rect key={k} x={L + k * w + 0.5} y={y} width={Math.max(1, w - 1)} height={base - y} fill={isM ? T.accent : so.win?.[k] === 'S' ? T.ink : T.ink3} opacity={isM ? 1 : (so.win?.[k] === 'S' ? 0.9 : 0.75) * (1 - 0.45 * dim)} />; })}
        {cap ? (() => { const k0 = so.vals.findIndex((v) => v > cap); if (k0 < 0) return null; const x0 = L + k0 * w - 4, x1 = R + 4, yb = top + 46;
          return <g opacity={grow}><path d={`M${x0} ${yb}L${x1} ${yb - 14}L${x1} ${yb + 6}L${x0} ${yb + 20}Z`} fill="#efebe4" />
            <path d={`M${x0} ${yb}L${x1} ${yb - 14}M${x0} ${yb + 20}L${x1} ${yb + 6}`} stroke={T.ink} strokeWidth={3} /></g>; })() : null}
        <line x1={L - 10} x2={R + 10} y1={base} y2={base} stroke={T.ink} strokeWidth={3} />
        <line x1={L - 10} x2={R + 10} y1={yOne} y2={yOne} stroke={T.ink} strokeWidth={2} strokeDasharray="10 8" opacity={0.7 * grow} />
        {dim > 0 ? <path d={`M${mx} ${my - 14}L${mx} ${my - 14 - 170 * dim}`} stroke={T.accent} strokeWidth={6} strokeLinecap="round" /> : null}
      </svg>
      <div style={{position: 'absolute', ...F, left: R - 200, top: yOne - (cap ? 56 : 46), width: 200, textAlign: 'right', fontWeight: 700, fontSize: cap ? 42 : 32, color: T.ink2, opacity: grow}}>{so.base}</div>
      <div style={{position: 'absolute', ...F, left: mx + 24, top: my - 14 - 170 - 70, width: 600, fontWeight: 800, fontSize: 96, color: T.accent, letterSpacing: -3, opacity: dim, transform: `scale(${0.9 + 0.1 * dim})`, transformOrigin: '0% 50%'}}>{so.midText}</div>
      {so.ends ? so.ends.map((t, i) => <div key={'e' + i} style={{position: 'absolute', ...F, left: i ? R - 320 : L - 20, top: i ? y1(so.vals[n - 1]) - (cap ? 84 : 62) : yOne - (cap ? 118 : 96), width: 320, textAlign: i ? 'right' : 'left', fontWeight: 800, fontSize: cap ? 64 : 44, color: T.ink, opacity: grow}}>{t}</div>) : null}
      <div style={{position: 'absolute', ...F, left: L, top: cap ? 300 : 330, width: 760, fontWeight: 800, fontSize: cap ? 66 : 60, color: T.ink, letterSpacing: -2, opacity: nt, wordBreak: 'keep-all'}}>{so.note}</div>
    </div>;
  }
  if (p.twin) {
    const tw = p.twin, B = p.beats; const a = B[Math.floor(tw.at)] ?? 0; const sc = 0.82;
    const push = interpolate(f, [0, (B[B.length - 1] ?? 0) + 160], [1, 1.03], CL);
    const half = (i: 0 | 1) => {
      const o = i === 0 ? 1 : g(f, a, 16);
      const sub: MonthGridProps = i === 0 ? {...p, twin: undefined, big: [], blank: true, steps: [{at: -1, mode: 'draw', dur: 1}, {at: -1, mode: 'fill', dur: 1}]}
        : {...p, twin: undefined, big: [], seed: p.seed + 'R', cells: tw.cells, blank: true, steps: [{at: tw.at, mode: 'draw', dur: 20}, {at: tw.at + 0.1, mode: 'fill', dur: tw.dur ?? 110}]};
      return <div key={i} style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `translateX(${i ? 470 : -470}px) translateY(40px) scale(${sc})`, transformOrigin: '50% 50%', opacity: o}}>
        <MonthGrid {...sub} />
      </div>;
    };
    return <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${push})`, transformOrigin: '50% 55%'}}>
      {half(0)}{half(1)}
      {tw.mid ? (() => { const am = (B[Math.floor(tw.mid.at)] ?? 1e9) + 8, o = g(f, am, 12), sc = 0.85 + 0.15 * g(f, am, 12, Easing.out(Easing.back(2.2)));
        return <div style={{position: 'absolute', ...F, left: 747, top: 380, width: 340, textAlign: 'center', opacity: o, transform: `scale(${sc})`, transformOrigin: '50% 60%', wordBreak: 'keep-all'}}>
          <div style={{fontWeight: 800, fontSize: 58, color: T.ink, lineHeight: 1.12, letterSpacing: -2}}>{tw.mid.pre}</div>
          <div style={{fontWeight: 800, fontSize: 176, color: T.accent, lineHeight: 1.05, letterSpacing: -4}}>{tw.mid.text}</div>
        </div>; })() : null}
      {tw.labels.map((t, i) => <div key={'l' + i} style={{position: 'absolute', ...F, left: i ? 1180 : 240, top: 196, width: 520, textAlign: 'center', fontWeight: 800, fontSize: 54, color: T.ink, letterSpacing: -2, opacity: i ? g(f, a, 14) : 1}}>{t}</div>)}
    </div>;
  }
  const r = (k: string) => random(p.seed + k);
  const B = p.beats; const at = (x: number | undefined) => { if (x === undefined) return 1e9; if (x < 0) return -1e9; const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  const n = p.cells.length, rows = Math.ceil(n / 12);
  const hasBig = (p.big ?? []).length > 0 || p.steps.some((s) => s.mode === 'pair');
  // 자리: 세로 31줄을 화면 높이 안에(제목 아래 ~ 자막 위), 큰 글이 있으면 왼쪽
  const top = 236, bot = 836, ch = (bot - top) / rows, cw = Math.min(62, ch * 2.6);
  const gx = hasBig ? 250 + r('gx') * 40 : (1920 - cw * 12) / 2, gw = cw * 12;
  const gap = 3 + r('gap') * 2, tilt = (r('tilt') - 0.5) * 1.6;
  const cell = (k: number) => { const row = Math.floor(k / 12), c = k % 12; return {x: gx + c * cw, y: top + row * ch, row, c}; };
  const st = (m: GridStep['mode']) => p.steps.find((s) => s.mode === m);
  const sDraw = st('draw'), sLight = st('light'), sFill = st('fill'), sFind = st('find'), sOnly = st('only'), sPair = st('pair');
  const dA = sDraw ? at(sDraw.at) : -1e9, dD = sDraw?.dur ?? 70;
  const lA = sLight ? at(sLight.at) : 1e9, lD = sLight?.dur ?? 90;
  const fA = sFill ? at(sFill.at) : 1e9, fD = sFill?.dur ?? 90;
  const rowFill = (row: number) => g(f, fA + (row / rows) * fD, 8, io);
  const oA = sOnly ? at(sOnly.at) : 1e9, oT = g(f, oA, 16, io);
  const pA = sPair ? at(sPair.at) : 1e9, pT = g(f, pA, 18, io);
  const zT = sOnly?.zoom ? g(f, oA + 10, 30, io) * (1 - pT) : 0;   // 12/8 덩어리 확대 — 확대 두 칸(pair)이 오면 되돌아감
  const hideAt = Math.min(sFind ? at(sFind.at) : 1e9, pA);   // 화살표·확대가 오면 큰 글은 비킨다
  const endF = (B[B.length - 1] ?? 0) + 160;
  const heroB = (p.big ?? []).find((b) => b.hero); const heroO = heroB ? 1 - g(f, dA - 6, 14, io) : 0;
  // 줄마다 카메라 한 걸음(U5 '같은 화면 8초' 막기, 12/6 첫 미리보기 s27 19초): 다가가기 + 좌우 번갈아 조금
  const stepT = B.map((b) => g(f, b, 24, io));
  const push = interpolate(f, [0, endF], [1, 1.02], CL) + 0.012 * stepT.reduce((a, t) => a + t, 0) / Math.max(1, B.length) * 3;
  const drift = stepT.reduce((a, t, i) => a + t * (i % 2 ? -1 : 1) * (10 + r('d' + i) * 8), 0);
  // 'only' 덩어리 동그라미: 그 값 칸들의 테두리 상자
  const only = sOnly?.val ? [...p.cells].map((v, k) => v === sOnly.val ? k : -1).filter((k) => k >= 0) : [];
  const ob = only.length ? only.map(cell).reduce((a, c) => ({x0: Math.min(a.x0, c.x), x1: Math.max(a.x1, c.x + cw), y0: Math.min(a.y0, c.y), y1: Math.max(a.y1, c.y + ch)}), {x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9}) : null;
  // fill 중 지금까지 칠해진 칸 수(값별) — 큰 글 count가 따라감
  const filled = (v: 'N' | 'S') => { let s = 0; for (let k = 0; k < n; k++) if (p.cells[k] === v) s += rowFill(cell(k).row) >= 0.5 ? 1 : 0; return s; };
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `translateX(${drift}px) scale(${push})`, transformOrigin: hasBig ? '30% 50%' : '50% 50%'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, ...(zT > 0 && ob ? {transform: `translate(${(960 - (ob.x0 + ob.x1) / 2) * zT}px, ${(700 - (ob.y0 + ob.y1) / 2) * zT}px) scale(${1 + ((sOnly!.zoom ?? 1) - 1) * zT})`, transformOrigin: `${(ob.x0 + ob.x1) / 2}px ${(ob.y0 + ob.y1) / 2}px`} : {})}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        <g transform={`rotate(${tilt} ${gx + gw / 2} ${(top + bot) / 2})`}>
          {[...p.cells].map((v, k) => {
            const c = cell(k); const on = g(f, dA + (k / n) * dD, 6); const li = sLight ? g(f, lA + (k / n) * lD, 6) : 0;
            const fl = v === 'N' ? rowFill(c.row) : 0;
            const isPair = sPair?.pair?.includes(k) ?? false;
            const dim = only.length ? (v === sOnly!.val ? 1 : (1 - 0.82 * oT) * (1 - 0.85 * zT)) : 1;   // 12/8 확대 중엔 덩어리 밖 칸이 제목 밑으로 번지지 않게
            const hi = only.length && v === sOnly!.val ? oT : 0;
            const cnt = p.blank && v === 'S' ? rowFill(c.row) : 0;   // 12/6 3차 심사 C: 센 S 칸은 짙은 회색(안 센 테두리 칸과 구분)
            const fill = fl > 0 ? T.accent : hi > 0 || cnt > 0 ? T.ink2 : T.ink3;
            const op = (fl > 0 ? (p.soft ? 0.2 + 0.32 * fl : 0.35 + 0.6 * fl) : cnt > 0 ? 0.3 + 0.45 * cnt : 0.3 + 0.25 * li * (1 - hi) + 0.45 * hi) * on * dim * (isPair ? 1 + pT : 1);
            if (p.blank && rowFill(c.row) < 0.5) return <rect key={k} x={c.x + gap / 2} y={c.y + gap / 2} width={cw - gap} height={ch - gap} rx={2} fill={hi > 0 ? T.ink2 : li > 0 ? T.ink3 : 'none'} fillOpacity={hi > 0 ? 0.9 * hi : 0.3 * li} stroke={T.ink2} strokeWidth={1.4} opacity={on * (0.55 + 0.45 * Math.max(li, hi)) * (hi > 0 || !only.length ? 1 : 1 - 0.6 * oT)} />;
            return <rect key={k} x={c.x + gap / 2} y={c.y + gap / 2} width={cw - gap} height={ch - gap} rx={2} fill={fill} opacity={Math.min(1, op)}
              stroke={isPair ? T.ink : li > 0 && fl === 0 && !hi ? T.ink2 : 'none'} strokeWidth={isPair ? 3 * pT : 1.5 * li} />;
          })}
          {ob ? <HandCircle cx={(ob.x0 + ob.x1) / 2} cy={(ob.y0 + ob.y1) / 2} rx={Math.min((ob.x1 - ob.x0) / 2 + 34 + r('cr') * 10, (ob.x0 + ob.x1) / 2 - gx + 8)} ry={(ob.y1 - ob.y0) / 2 + 26} p={g(f, oA + 20, 22, io)} color={T.ink} /> : null}
        </g>
      </svg>
      {/* 머리글: 위 1~12월, 왼쪽 해(yearEvery마다) */}
      {Array.from({length: 12}, (_, c) => <div key={'m' + c} style={{position: 'absolute', ...F, left: gx + c * cw, top: top - 44, width: cw, textAlign: 'center', fontWeight: 700, fontSize: p.yz ?? 26, color: T.ink2, opacity: g(f, dA, 12) * (1 - zT)}}>{c + 1}{c === 0 ? <span style={{fontSize: (p.yz ?? 26) * 0.7}}>{p.monthLabel}</span> : null}</div>)}
      {Array.from({length: rows}, (_, row) => (row % p.yearEvery === 0 || row === rows - 1) ? <div key={'y' + row} style={{position: 'absolute', ...F, left: gx - 104 - ((p.yz ?? 26) - 26) * 2.4, top: top + row * ch + ch / 2 - (p.yz ?? 26) * 0.58, width: 92 + ((p.yz ?? 26) - 26) * 2.4, textAlign: 'right', fontWeight: 700, fontSize: p.yz ?? 26, lineHeight: 1.1, color: T.ink2, opacity: g(f, dA + (row / rows) * dD, 10) * (1 - zT)}}>{p.y0 + row}</div> : null)}
      </div>
      {/* find: 격자 오른쪽에서 화살표 + 물음(주황 글자) */}
      {sFind ? (() => { const a = at(sFind.at), o = g(f, a + 4, 12), ar = g(f, a + 10, 16, io); const ty = top + (bot - top) * (0.05 + r('fy') * 0.06), x0 = gx + gw + 40;
        return <>
          <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
            <path d={`M${x0 + 180} ${ty + 70}Q${x0 + 60} ${ty + 90} ${x0 + 6} ${ty + 30}M${x0 + 6} ${ty + 30}L${x0 + 36} ${ty + 36}M${x0 + 6} ${ty + 30}L${x0 + 14} ${ty + 60}`} fill="none" stroke={T.accent} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ar} />
          </svg>
          <div style={{position: 'absolute', ...F, left: x0 + 60, top: ty + 96, width: 1920 - x0 - 120, fontWeight: 800, fontSize: 64, lineHeight: 1.15, color: T.accent, opacity: o, letterSpacing: -2, wordBreak: 'keep-all'}}>{sFind.text}</div>
        </>; })() : null}
      {/* pair: 두 칸을 오른쪽에 크게 나란히(왼쪽 회색·오른쪽 주황 등 칸 값 그대로) */}
      {sPair?.pair ? sPair.pair.map((k, i) => { const c = cell(k); const v = p.cells[k]; const W = 300, X = gx + gw + 150 + i * (W + 60) + (i ? r('px') * 20 : 0), Y = 400;
        const x = interpolate(pT, [0, 1], [c.x, X]), y = interpolate(pT, [0, 1], [c.y, Y]), w = interpolate(pT, [0, 1], [cw, W]), h = interpolate(pT, [0, 1], [ch, W * 0.62]);
        return <React.Fragment key={'p' + i}>
          <div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 4, background: v === 'N' ? T.accent : T.ink2, opacity: pT > 0 ? (v === 'N' ? 0.95 : 0.66) : 0}} />
          <div style={{position: 'absolute', ...F, left: X - 40, top: Y + W * 0.62 + 18, width: W + 80, textAlign: 'center', fontWeight: 800, fontSize: 52, color: v === 'N' ? T.accent : T.ink, opacity: g(f, pA + 14 + i * 10, 12)}}>{sPair.pairText?.[i]}</div>
        </React.Fragment>; }) : null}
      {/* 큰 글 — 오른쪽 빈자리, 줄마다 하나 */}
      {heroB && heroO > 0 ? <div style={{position: 'absolute', ...F, left: 160, top: 300, width: 1600, textAlign: 'center', opacity: heroO, fontWeight: 800, fontSize: 132, lineHeight: 1.12, color: T.ink, letterSpacing: -4, wordBreak: 'keep-all'}}>{heroB.text}</div> : null}
      {(p.big ?? []).map((b, k, all) => { const a0 = at(b.at), a1 = k + 1 < all.length ? at(all[k + 1].at) : 1e9; const o = g(f, a0 + 6, 10) * (1 - g(f, Math.min(a1, hideAt), 8)) * (b.hero ? 1 - heroO : 1); if (o <= 0) return null; const sc = 0.88 + 0.12 * g(f, a0 + 6, 10, Easing.out(Easing.back(2.2)));
        const txt = b.count ? `${Math.min(b.count.to, filled(b.count.from)).toLocaleString('en-US')}${b.text}` : b.text;
        const up = sOnly?.zoom ? zT : 0;   // 덩어리 확대 중엔 위 가운데로
        const L = interpolate(up, [0, 1], [gx + gw + 120, 160]), Wd = interpolate(up, [0, 1], [1920 - (gx + gw + 120) - 90, 1600]);
        return <div key={k} style={{position: 'absolute', ...F, left: L, top: interpolate(up, [0, 1], [360 + (r('by' + k) - 0.5) * 40, 196]), width: Wd, textAlign: 'center', opacity: o, transform: `scale(${sc})`, transformOrigin: '50% 80%', wordBreak: 'keep-all'}}>
          {b.pre ? <div style={{fontWeight: 800, fontSize: b.preZ ?? 56, color: T.ink, lineHeight: 1.15, letterSpacing: b.preZ ? -2 : 0}}>{b.pre}</div> : null}
          <div style={{fontWeight: 800, fontSize: Math.min(176, Math.max(96, Math.floor((Wd - 20) / [...b.text].reduce((a, c) => a + (/[ㄱ-힝]/.test(c) ? 1 : /\s/.test(c) ? 0.3 : 0.62), b.count ? 1.9 : 0)))), color: b.accent ? T.accent : b.gray ? T.ink2 : T.ink, lineHeight: 1.08, letterSpacing: -3}}>{txt}</div>
        </div>; })}
    </div>
  );
};
