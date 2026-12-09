// 분기 흐름선 세 줄(Flow3) — BD-1 1차·2차·그 밖 석 달마다 ㎡당 가운데 값(2026-12-09 motion). TallyFrame 자식.
// 경쟁 #7·#9(shot_plan): 선 하나씩 그려지며 사건 세로줄. 우리: 세 줄을 한 판에, 줄 박자마다 그 말의 선만 굵게(나머지 옅게),
//   7장은 같은 선 위에 창(기간)을 씌우고 오른쪽 막대 두 개가 창에 따라 뒤집힌다('같은 자료, 다른 창').
// x = 분기 칸(2023Q1=0, 점은 칸 가운데) · marks x는 날짜 위치(2024-11-27 ≈ 7.63) · steps: upto(이 칸까지 그림)·hi(굵게 할 줄, -1 = 셋 다 같게)·from(굵은 구간 시작)
// 숫자·글자는 전부 props(ep/BD-1/motion_preview/bd1motion.py가 calc_out_1207m_e·대본과 assert). 색: 1차 주황·2차 청록·그 밖 짙은 회색(visual 판과 같음).
import React from 'react';
import {interpolate, useCurrentFrame, Easing} from 'remotion';
import {T, F, CL} from '../parts/fm';
import {TEAL} from './DongMap';

const DG = '#424248';
export type Flow3Props = {
  seed: string; q: string[]; series: number[][]; names: string[];
  marks: {x: number; label: string}[];
  steps: {at: number; upto: number; hi: number; from?: number}[];
  windows?: {at: number; x0: number; x1: number; label: string; v: number[]}[];
  beats: number[];
};
const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});

export const Flow3: React.FC<Flow3Props> = (p) => {
  const f = useCurrentFrame();
  const B = p.beats; const at = (x: number) => { if (x < 0) return -1e9; const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  const COL = [T.accent, TEAL, DG];
  const hasWin = (p.windows ?? []).length > 0;
  const PX0 = 200, PX1 = hasWin ? 1180 : 1400, PY0 = 290, PY1 = 765;   // 12/9 첫 미리보기: 820이면 해 글자가 출처 줄과 겹침
  const n = p.q.length; const all = p.series.flat(); const vmin = Math.floor(Math.min(...all) / 500) * 500, vmax = Math.ceil(Math.max(...all) / 500) * 500;
  const X = (i: number) => PX0 + (PX1 - PX0) * i / n; const Y = (v: number) => PY1 - (PY1 - PY0) * (v - vmin) / (vmax - vmin);
  // 지금 그려진 끝(칸 번호, 소수) · 굵게 할 줄 · 굵은 구간 시작
  let upto = 0, hi = -1, from = 0, hiT = 0;
  p.steps.forEach((s, k) => {
    const t0 = at(s.at) + 6; if (f < t0 && s.at >= 0) return;
    const prev = k > 0 ? p.steps[k - 1].upto : 0; const dur = s.at < 0 ? 1 : Math.max(30, (s.upto - prev) * 14);
    upto = s.at < 0 ? s.upto : prev + (s.upto - prev) * g(f, t0, dur, io); hi = s.hi; from = s.from ?? 0; hiT = s.at < 0 ? 1 : g(f, t0, 16);
  });
  const path = (vals: number[], a: number, b: number) => {
    const pts: string[] = []; const end = Math.min(b, n - 1);
    for (let i = a; i <= Math.floor(end); i++) pts.push(`${X(i + 0.5).toFixed(1)},${Y(vals[i]).toFixed(1)}`);
    if (end > Math.floor(end) && Math.floor(end) + 1 < n) { const i = Math.floor(end), t = end - i; pts.push(`${X(i + 0.5 + t).toFixed(1)},${Y(vals[i] + (vals[i + 1] - vals[i]) * t).toFixed(1)}`); }
    return pts.join(' ');
  };
  const endF = (B[B.length - 1] ?? 0) + 160;
  const push = interpolate(f, [0, endF], [1, 1.035], CL);
  // 창
  const W = p.windows ?? []; let wi = -1; W.forEach((w, k) => { if (f >= at(w.at)) wi = k; });
  const wPrev = wi > 0 ? W[wi - 1] : null, wCur = wi >= 0 ? W[wi] : null; const wt = wCur ? g(f, at(wCur.at) + 6, 26, io) : 0;
  const wx0 = wCur ? (wPrev ? wPrev.x0 + (wCur.x0 - wPrev.x0) * wt : wCur.x0) : 0, wx1 = wCur ? wCur.x1 : 0, wo = wCur ? (wPrev ? 1 : wt) : 0;
  const bv = wCur ? wCur.v.map((v, k) => (wPrev ? wPrev.v[k] + (v - wPrev.v[k]) * wt : v * wt)) : [0, 0];
  const years = Array.from(new Set(p.q.map((s) => s.slice(0, 4))));
  const ticks: number[] = []; for (let v = vmin; v <= vmax; v += 500) ticks.push(v);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${push})`, transformOrigin: '40% 55%'}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        {ticks.map((v) => <line key={v} x1={PX0} x2={PX1} y1={Y(v)} y2={Y(v)} stroke={T.ink3} strokeOpacity={0.35} strokeWidth={2} strokeDasharray="2 10" strokeLinecap="round" />)}
        <path d={`M${PX0} ${PY1 + 4}L${PX1} ${PY1 + 2}`} stroke={T.ink} strokeWidth={4} strokeLinecap="round" />
        {wo > 0 ? <rect x={X(wx0)} y={PY0 - 30} width={X(wx1) - X(wx0)} height={PY1 - PY0 + 30} fill={T.ink} opacity={0.08 * wo} /> : null}
        {wo > 0 ? <path d={`M${X(wx0)} ${PY0 - 30}L${X(wx0)} ${PY1}M${X(wx1)} ${PY0 - 30}L${X(wx1)} ${PY1}`} stroke={T.ink} strokeWidth={4} opacity={wo} /> : null}
        {p.marks.map((m, k) => <line key={k} x1={X(m.x)} x2={X(m.x)} y1={PY0 - 10} y2={PY1} stroke={k === 0 ? T.accent : TEAL} strokeWidth={3} strokeDasharray="10 9" opacity={g(f, (B[0] ?? 0) + k * 8, 14)} />)}
        {p.series.map((vals, k) => {
          const isHi = hi === k || hi < 0; const sw = hi < 0 ? 7 : interpolate(hiT, [0, 1], [6, isHi ? 10 : 5]); const op = hi < 0 ? 1 : interpolate(hiT, [0, 1], [1, isHi ? 1 : 0.32]);
          return <g key={k}>
            <polyline points={path(vals, 0, upto)} fill="none" stroke={COL[k]} strokeWidth={sw} strokeOpacity={op} strokeLinejoin="round" strokeLinecap="round" />
            {hi === k && from > 0 && upto > from ? <polyline points={path(vals, from, upto)} fill="none" stroke={COL[k]} strokeWidth={16} strokeOpacity={0.35 * hiT} strokeLinejoin="round" strokeLinecap="round" /> : null}
            {upto > 0 ? <circle cx={X(Math.min(upto, n - 1) + 0.5)} cy={Y(upto >= n - 1 ? vals[n - 1] : vals[Math.floor(upto)] + (vals[Math.min(Math.floor(upto) + 1, n - 1)] - vals[Math.floor(upto)]) * (upto - Math.floor(upto)))} r={isHi ? 11 : 7} fill={COL[k]} opacity={op} /> : null}
          </g>;
        })}
      </svg>
      {/* 눈금 값 · 해 · 세로줄 이름 · 줄 끝 이름 */}
      {ticks.map((v) => <div key={v} style={{position: 'absolute', ...F, left: PX0 - 150, top: Y(v) - 20, width: 130, textAlign: 'right', fontWeight: 700, fontSize: 32, color: T.ink2}}>{v.toLocaleString()}</div>)}
      {years.map((y) => { const i = p.q.indexOf(y + 'Q1'); return <div key={y} style={{position: 'absolute', ...F, left: X(i + 2) - 80, top: PY1 + 16, width: 160, textAlign: 'center', fontWeight: 800, fontSize: 38, color: T.ink}}>{y}</div>; })}
      {p.marks.map((m, k) => <div key={k} style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: X(m.x) - 200, top: PY0 - 62 - k * 0, width: 400, textAlign: 'center', fontWeight: 800, fontSize: 34, color: k === 0 ? T.accent : TEAL, opacity: g(f, (B[0] ?? 0) + 6 + k * 8, 14), transform: `translateX(${k === 1 ? -60 : 0}px)`}}>{m.label}</div>)}
      {p.series.map((vals, k) => { const isHi = hi === k || hi < 0; const o = g(f, (B[0] ?? 0) + 10, 14) * (hi < 0 ? 1 : interpolate(hiT, [0, 1], [1, isHi ? 1 : 0.45]));
        const e = Math.min(upto, n - 1); const yv = vals[Math.floor(e)] + ((vals[Math.min(Math.floor(e) + 1, n - 1)] ?? 0) - vals[Math.floor(e)]) * (e - Math.floor(e));
        const ys = p.series.map((vv) => Y(vv[Math.floor(e)] + ((vv[Math.min(Math.floor(e) + 1, n - 1)] ?? 0) - vv[Math.floor(e)]) * (e - Math.floor(e))));
        const ord = [0, 1, 2].sort((a, b) => ys[a] - ys[b]); const lab = [...ys]; ord.forEach((j, m) => { if (m > 0) lab[j] = Math.max(lab[j], lab[ord[m - 1]] + 50); });
        const dy = lab[k] - Y(yv); // 12/9: 줄 끝이 붙으면 이름을 50px씩 떼어 놓음('1차'·'2차' 겹침)
        return <div key={k} style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: X(e + 0.5) + 40, top: Y(yv) - 26 + dy, fontWeight: 800, fontSize: 44, color: COL[k], opacity: o}}>{p.names[k]}</div>; })}
      {/* 창 막대 두 개(1차 · 그 밖) — 창 바뀌면 높이가 넘어간다 */}
      {wCur ? <div style={{position: 'absolute', left: 1400, top: 250, width: 440, height: 620, opacity: g(f, at(W[0].at) + 6, 14)}}>
        <div style={{...F, whiteSpace: 'nowrap', textAlign: 'center', fontWeight: 800, fontSize: 50, color: T.ink}}>{wCur.label}</div>
        {[0, 1].map((k) => { const h = 380 * bv[k] / 60; const c = k === 0 ? T.accent : DG; const win = bv[k] >= bv[1 - k];
          return <React.Fragment key={k}>
            <div style={{position: 'absolute', left: 50 + k * 200, bottom: 70, width: 140, height: h, background: c}} />
            <div style={{position: 'absolute', ...F, left: 20 + k * 200, bottom: 80 + h, width: 200, textAlign: 'center', fontWeight: 800, fontSize: 76, letterSpacing: -2, color: win ? c : T.ink2}}>{Math.round(bv[k])}%</div>
            <div style={{position: 'absolute', ...F, left: 20 + k * 200, bottom: 10, width: 200, textAlign: 'center', fontWeight: 800, fontSize: 42, color: c}}>{k === 0 ? p.names[0] : p.names[2]}</div>
          </React.Fragment>; })}
      </div> : null}
    </div>
  );
};
