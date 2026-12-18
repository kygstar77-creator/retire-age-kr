// 자체 동 칸 지도(DongMap) — BD-1 분당 145곳(2026-12-09 motion). TallyFrame 자식.
// 경쟁: shot_plan #3·#19·#23·#25 — 모두 실제 지도 화면 위에 칠함. 우리: 실제 지형·남의 지도를 베끼지 않는다 —
//   동 이름만 있는 손그림 칸(자리만 대략 남북·동서 순서), 칸 안에 단지 점. 칸은 기울기·크기 흔들림(12/4 교훈 '반듯한 칸 = AI 티').
// 점 k: 0 표본(145) · 1 빠진 중 비교 됨 · 2 빠진 중 내린 곳 · 3 빠진 중 비교 안 됨 / g: 0 그 밖 · 1 1차 · 2 2차
// steps(줄 박자 at): show 'k0'|'drop'(seq 프레임마다 하나씩) · dim · gray · fill 'cmp' · mark1 · heat · hide · grp 1|2
// open: 동 칸 안 큰 숫자 + 손 동그라미 · big: 오른쪽 빈자리 큰 글 하나(줄마다). 주황은 그 화면의 답만.
// 숫자·글자는 전부 props(ep/BD-1/motion_preview/bd1motion.py가 calc·대본과 assert).
import React from 'react';
import {interpolate, useCurrentFrame, Easing, random} from 'remotion';
import {T, F, CL, HandCircle} from '../parts/fm';

export const TEAL = '#00807a';   // 2차 청록 — visual bd1boards.py TE (0,128,122)와 같음
export type DongCell = {name: string; c: number; r: number; w: number; h: number};
export type DongDot = {d: number; g: number; k: number};
export type DongStep = {at: number; show?: 'k0' | 'drop'; seq?: number; dim?: boolean; gray?: boolean; fill?: 'cmp'; mark1?: boolean; heat?: boolean; hide?: boolean; grp?: number};
export type DongMapProps = {
  seed: string; dongs: DongCell[]; dots: DongDot[]; heat: Record<string, number>;
  drawAt: number; steps: DongStep[];
  open?: {at: number; dong: number; text: string}[];
  big?: {at: number; text: string; pre?: string | null; accent?: boolean; color?: string}[];
  beats: number[];
};

const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});
const wobble = (x: number, y: number, w: number, h: number, r: (k: string) => number, k: string) => {
  const j = (s: string, m = 9) => (r(k + s) - 0.5) * m;
  const p = [[x + j('a'), y + j('b')], [x + w + j('c'), y + j('d')], [x + w + j('e'), y + h + j('f')], [x + j('g'), y + h + j('h')]];
  const mid = (a: number[], b: number[], s: string) => [(a[0] + b[0]) / 2 + j(s + 'x', 8), (a[1] + b[1]) / 2 + j(s + 'y', 8)];
  const m = [mid(p[0], p[1], '1'), mid(p[1], p[2], '2'), mid(p[2], p[3], '3'), mid(p[3], p[0], '4')];
  return `M${p[0][0]} ${p[0][1]}Q${m[0][0]} ${m[0][1]} ${p[1][0]} ${p[1][1]}Q${m[1][0]} ${m[1][1]} ${p[2][0]} ${p[2][1]}Q${m[2][0]} ${m[2][1]} ${p[3][0]} ${p[3][1]}Q${m[3][0]} ${m[3][1]} ${p[0][0]} ${p[0][1]}Z`;
};

export const DongMap: React.FC<DongMapProps> = (p) => {
  const f = useCurrentFrame();
  const r = (k: string) => random(p.seed + k);
  const R = (k: string) => random('dm' + k);          // 점 자리는 쓰임마다 같아야 한다(장면이 바뀌어도 같은 지도)
  const B = p.beats; const at = (x: number | undefined) => { if (x === undefined) return 1e9; if (x < 0) return -1e9; const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  const hasBig = (p.big ?? []).length > 0;
  // 지도 자리: 큰 글이 있으면 왼쪽 2/3
  const cols = Math.max(...p.dongs.map((d) => d.c + d.w)), rows = Math.max(...p.dongs.map((d) => d.r + d.h));
  const X0 = hasBig ? 110 : 330, X1 = hasBig ? 1240 : 1590, Y0 = 205, Y1 = 845;   // 12/9 첫 미리보기: 872면 아래 출처 줄과 금곡·구미 칸이 겹침
  // 12/19 최소 글자 54px(B-61): 정사각 칸(U×U)이면 높이에 묶여 칸 폭 128~175px — 54px 동 이름(3자 약 160px)이 안 들어갔다.
  //   손그림 칸은 자리만 대략이라(위 설명) 가로를 넓힌다: 가로 단위 Ux는 높이 단위 Uy의 1.8배까지.
  const Uy = (Y1 - Y0) / rows, Ux = Math.min((X1 - X0) / cols, Uy * 1.8), ox = X0 + ((X1 - X0) - Ux * cols) / 2, oy = Y0;
  const NAME = 54; const numPx = (c: {W: number}) => Math.max(54, Math.min(80, c.W / 2.3));
  const gap = 12;
  const cells = p.dongs.map((d, i) => ({...d, x: ox + d.c * Ux + gap / 2, y: oy + d.r * Uy + gap / 2, W: d.w * Ux - gap, Hh: d.h * Uy - gap, rot: (R('rot' + i) - 0.5) * 5}));
  // 점 자리: 동마다 이름 아래 칸 안에 줄지어(조금 흔들림) — 표본(k0) 먼저, 빠진 곳 뒤
  const per: Record<number, number[]> = {};
  p.dots.forEach((d, i) => { (per[d.d] ??= []).push(i); });
  const pos: {x: number; y: number}[] = new Array(p.dots.length);
  Object.entries(per).forEach(([di, ids]) => {
    const c = cells[+di]; const n = ids.length; const ix = c.x + 18, iy = c.y + 70, iw = c.W - 36, ih = c.Hh - 80;   // 이름 54px(위 8~62) 아래부터
    const nc = Math.max(1, Math.ceil(Math.sqrt(n * iw / Math.max(ih, 1)))), nr = Math.ceil(n / nc);
    const sx = iw / nc, sy = Math.min(ih / Math.max(nr, 1), 30);
    ids.forEach((id, k) => { const a = k % nc, b = Math.floor(k / nc); pos[id] = {x: ix + sx * (a + 0.5) + (R('px' + id) - 0.5) * sx * 0.35, y: iy + sy * (b + 0.5) + (R('py' + id) - 0.5) * sy * 0.3}; });
  });
  // 점 상태: steps 차례로 덮어쓰기
  const k0 = p.dots.map((d, i) => i).filter((i) => p.dots[i].k === 0), dr = p.dots.map((d, i) => i).filter((i) => p.dots[i].k !== 0);
  const rank = new Map<number, number>(); k0.forEach((i, n) => rank.set(i, n)); dr.forEach((i, n) => rank.set(i, n));
  const dotState = (i: number) => {
    const d = p.dots[i]; let vis = 0, dim = 0, gray = 0, fillT = 1e9, markT = 1e9, grpT = 1e9, hideT = 1e9;
    p.steps.forEach((s) => {
      const t0 = at(s.at) + 6;
      if (s.show === (d.k === 0 ? 'k0' : 'drop')) { const t = t0 + (s.seq ? (rank.get(i) ?? 0) * s.seq : 0); vis = s.at < 0 ? 1 : g(f, t, 8, Easing.out(Easing.back(2))); if (s.dim) dim = 1; if (s.gray) gray = 1; }
      if (s.dim && s.show === undefined && d.k === 0) dim = g(f, t0, 12);
      if (s.fill === 'cmp' && d.k === 2) fillT = t0 + (rank.get(i) ?? 0) * 0.8;
      if (s.mark1 && d.k !== 0 && d.g === 1) markT = t0;
      if (s.grp !== undefined && d.k === 0 && d.g === s.grp) grpT = t0 + (s.seq ? p.dots.slice(0, i).filter((x) => x.k === 0 && x.g === s.grp).length * s.seq : 0);
      if (s.hide) hideT = t0;
    });
    return {vis, dim, gray, fill: g(f, fillT, 8), mark: g(f, markT, 10, Easing.out(Easing.back(2))), grp: g(f, grpT, 8, Easing.out(Easing.back(2))), hide: g(f, hideT, 14, io)};
  };
  const heatT = (() => { const s = p.steps.find((x) => x.heat); return s ? at(s.at) + 6 : 1e9; })();
  const hv = Object.values(p.heat); const hmin = Math.min(...hv), hmax = Math.max(...hv);
  const endF = (B[B.length - 1] ?? 0) + 160;
  // 카메라: 천천히 다가가기 + 숫자 열린 동 쪽으로 조금(U5 — 같은 화면 8초 넘지 않게)
  const push = interpolate(f, [0, endF], [1, 1.045], CL);
  let camX = 0, camY = 0;
  (p.open ?? []).forEach((o) => { const c = cells[o.dong]; const t = g(f, at(o.at), 24, io); camX += ((960 - (c.x + c.W / 2)) * 0.06 - camX) * t; camY += ((540 - (c.y + c.Hh / 2)) * 0.05 - camY) * t; });
  const dA = at(p.drawAt);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `translate(${camX}px, ${camY}px) scale(${push})`, transformOrigin: '36% 52%'}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        {cells.map((c, i) => {
          const draw = p.drawAt < 0 ? 1 : g(f, dA + i * 3, 18, io);
          const v = p.heat[String(i)]; const ho = v === undefined ? 0 : g(f, heatT + (hmax - v) / (hmax - hmin + 1e-9) * 40, 14) * (0.12 + 0.8 * (v - hmin) / (hmax - hmin + 1e-9));
          const d = wobble(c.x, c.y, c.W, c.Hh, r, 'c' + i);
          return <g key={i} transform={`rotate(${c.rot} ${c.x + c.W / 2} ${c.y + c.Hh / 2})`}>
            {ho > 0 ? <path d={d} fill={T.ink} opacity={ho * 0.85} /> : null}
            <path d={d} fill="none" stroke={T.ink} strokeWidth={4} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          </g>;
        })}
        {p.dots.map((d, i) => {
          const s = dotState(i); if (s.vis <= 0) return null; const q = pos[i]; const op = s.vis * (1 - s.hide) * (1 - 0.82 * s.dim * (1 - s.grp));
          if (op <= 0.01) return null;
          if (d.k === 0) {
            const base = s.gray ? T.ink3 : T.ink; const col = s.grp > 0 ? (d.g === 1 ? T.accent : d.g === 2 ? TEAL : T.ink) : base;   // grp 0 = 선정 안 된 곳 먹색(12/9 심사 C: '나머지' 말에 화면)
            return <circle key={i} cx={q.x} cy={q.y} r={9 * (0.6 + 0.4 * s.vis) * (1 + 0.25 * s.grp)} fill={col} opacity={s.grp > 0 ? 1 : op} />;
          }
          const fillC = d.k === 2 ? T.fall : T.ink;
          return <g key={i} opacity={op / Math.max(s.vis, 1e-3) * s.vis}>
            <circle cx={q.x} cy={q.y} r={9.5 * (0.6 + 0.4 * s.vis)} fill={s.mark > 0 ? T.accent : s.fill > 0 ? fillC : 'none'} fillOpacity={s.mark > 0 ? 1 : s.fill} stroke={s.mark > 0 ? T.accent : d.k === 2 && s.fill > 0 ? T.fall : T.ink} strokeWidth={3.5} />
            {d.k === 2 && s.fill > 0 ? <path d={`M${q.x + 22} ${q.y - 14}L${q.x + 22} ${q.y - 14 + 30 * s.fill}M${q.x + 13} ${q.y - 23 + 30 * s.fill}L${q.x + 22} ${q.y - 14 + 30 * s.fill}L${q.x + 31} ${q.y - 23 + 30 * s.fill}`} fill="none" stroke={T.fall} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" /> : null}
            {s.mark > 0 ? <circle cx={q.x} cy={q.y} r={14 + 16 * s.mark} fill="none" stroke={T.accent} strokeWidth={4} opacity={s.mark} /> : null}
          </g>;
        })}
      </svg>
      {/* 동 이름 — 칸 왼쪽 위 */}
      {cells.map((c, i) => {
        const o = p.drawAt < 0 ? 1 : g(f, dA + i * 3 + 8, 12); const v = p.heat[String(i)]; const dark = v !== undefined && f > heatT && (v - hmin) / (hmax - hmin + 1e-9) > 0.55;
        return <div key={i} style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: c.x + 16, top: c.y + 8, fontWeight: 800, fontSize: NAME, lineHeight: 1, letterSpacing: -1, color: dark ? '#fff' : T.ink, opacity: o, transform: `rotate(${c.rot}deg)`, transformOrigin: `${c.W / 2 - 16}px ${c.Hh / 2 - 10}px`}}>{c.name}</div>;
      })}
      {/* 동 칸 안 큰 숫자 + 손 동그라미 */}
      {(p.open ?? []).map((o, k) => {
        const c = cells[o.dong]; const t = g(f, at(o.at) + 4, 12, Easing.out(Easing.back(2.2))); if (t <= 0) return null;
        // 동그라미는 말이 닿는 동 하나만 — 다음 숫자(마지막은 오른쪽 큰 글)가 열리면 지운다(12/9 PD 요청, 12/17)
        const nextAt = p.open![k + 1]?.at ?? (p.big ?? []).find((x) => x.at > o.at)?.at; const ring = 1 - (nextAt === undefined ? 0 : g(f, at(nextAt), 10, io));
        const v = p.heat[String(o.dong)]; const dark = v !== undefined && (v - hmin) / (hmax - hmin + 1e-9) > 0.55;
        return <React.Fragment key={k}>
          <div style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: c.x - 40, top: c.y + 60 + (c.Hh - 60) / 2 - numPx(c) * 0.5, width: c.W + 80, textAlign: 'center', fontWeight: 800, fontSize: numPx(c), lineHeight: 1, letterSpacing: -3, color: dark ? '#fff' : T.ink, opacity: t, transform: `scale(${0.7 + 0.3 * t})`}}>{o.text}</div>
          <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible', opacity: ring}}><HandCircle cx={c.x + c.W / 2} cy={c.y + 60 + (c.Hh - 60) / 2 + 2} rx={numPx(c) * 1.22} ry={numPx(c) * 0.62} p={g(f, at(o.at) + 10, 18, io)} color={T.accent} /></svg>
        </React.Fragment>;
      })}
      {/* 색 설명 — 세 색으로 가를 때만(12/17 PD: 12/9 visual·motion 요청) */}
      {p.steps.filter((s) => s.grp !== undefined).map((s, k) => { const o = g(f, at(s.at) + 6, 10); if (o <= 0) return null;
        return <div key={'lg' + k} style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: 1300, top: 640 + k * 74, display: 'flex', alignItems: 'center', gap: 18, opacity: o, fontWeight: 800, fontSize: 54, color: T.ink}}>   {/* 12/19 40→54 */}
          <span style={{width: 32, height: 32, borderRadius: 16, background: s.grp === 1 ? T.accent : s.grp === 2 ? TEAL : T.ink}} />{s.grp === 1 ? '선도지구' : s.grp === 2 ? '추가 선정' : '선정 안 됨'}</div>; })}
      {/* 큰 글 — 오른쪽 빈자리, 줄마다 하나 */}
      {(p.big ?? []).map((b, k, all) => { const a0 = at(b.at), a1 = k + 1 < all.length ? at(all[k + 1].at) : 1e9; const o = g(f, a0 + 6, 10) * (1 - g(f, a1, 8)); if (o <= 0) return null; const sc = 0.86 + 0.14 * g(f, a0 + 6, 10, Easing.out(Easing.back(2.2)));
        const col = b.color === 'teal' ? TEAL : b.accent ? T.accent : T.ink;
        return <div key={k} style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: 1240, top: 360, width: 520,   /* 12/9: 1290이면 '14% ~ 59%'가 오른쪽 끝을 넘음 · 12/19: 카메라 당김(push·camX)으로 오른쪽이 약 1.1배 밀린다 — 폭 520으로 줄이고 54px 앞글은 줄바꿈 */ textAlign: 'center', opacity: o, transform: `scale(${sc})`, transformOrigin: '50% 80%'}}>
          {b.pre ? <div style={{fontWeight: 800, fontSize: 54, color: T.ink, lineHeight: 1.15, whiteSpace: 'normal', wordBreak: 'keep-all'}}>{b.pre}</div> : <div style={{height: 62}} />}
          <div style={{fontWeight: 800, fontSize: Math.max(54, Math.min(172, Math.floor(480 / [...b.text].reduce((a, c) => a + (/[ㄱ-힝→↑]/.test(c) ? 1 : /\s/.test(c) ? 0.3 : /[%~]/.test(c) ? 0.85 : 0.62), 0)))), color: col, lineHeight: 1.0, letterSpacing: -4}}>{b.text}</div>
        </div>; })}
    </div>
  );
};
