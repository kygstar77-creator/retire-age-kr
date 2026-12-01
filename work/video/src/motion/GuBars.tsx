// 서울 25개 구 '2021년 꼭대기 대비 요즘 가운데 값' 가로 막대(GuBars) — NDG-1 3장(2026-11-30 PD, GapBars 틀을 25줄용으로 새로 짬). TallyFrame 자식.
// 줄마다 화면에 새 일 하나(U5): ① 100% 선(2021년 꼭대기)이 그어지고 막대가 위→아래로 하나씩 자람(이름 없음, 낮은 구가 위)
// ② '서울 전체' 세로 점선(이름은 강조 묶음 바로 아래 줄 높이 — 그 줄 막대는 100% 전에 끝나 빈자리, 11/30 스틸) ③ 강조 구(노도강 셋)만 주황 + 이름 + 손 동그라미, 나머지는 옅게.
// 작은 글자 줄 늘리지 않음(판 OCR 줄 중앙 8개 이하): 이름은 강조 묶음 한 줄(hiText) + 점선 이름 + 100% 선 이름 + 눈금 둘만(11/30 스틸: 줄마다 이름은 25줄 간격 24px라 겹침).
// 숫자는 전부 props(편 스크립트가 calc_seoul 출력과 assert). 반복 방지: seed로 자라는 박자 흔들림.
import React from 'react';
import {interpolate, useCurrentFrame, Easing, random} from 'remotion';
import {T, F, CL, HandCircle} from '../parts/fm';

export type GuRow = {name: string; v: number};          // v = % (100 = 2021년 꼭대기)
export type GuBarsProps = {
  seed: string;
  rows: GuRow[];                       // 낮은 순(위가 가장 덜 돌아온 구)
  min: number; max: number; ticks: number[];
  base: {v: number; text: string};     // 100% 선
  all: {v: number; text: string; at: number};   // 서울 전체 점선
  his: number[]; hiAt: number; hiText: string;  // 강조 줄 번호(노도강)
  growAt: number;
  beats: number[];
};

const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});

export const GuBars: React.FC<GuBarsProps> = (p) => {
  const f = useCurrentFrame();
  const B = p.beats; const at = (x: number) => { if (x < 0) return -1e9; const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  const N = p.rows.length, YT = 250, YB = 850, RH = (YB - YT) / N, BH = Math.min(16, RH * 0.62);
  const XL = 300, XR = 1660;   // 12/1 PD: 이름표 왼쪽 끝이 가장자리 10px(새 심사관) → 40px 안으로
  const X = (v: number) => XL + (v - p.min) / (p.max - p.min) * (XR - XL);
  const Yc = (i: number) => YT + RH * (i + 0.5);
  const grA = at(p.growAt), aA = at(p.all.at), hA = at(p.hiAt);
  const endF = (B[B.length - 1] ?? 0) + 160;
  const z = interpolate(f, [0, endF], [1, 1.03], CL);
  const baseO = g(f, Math.max(0, grA - 20), 24, io);
  const step = Math.max(2, Math.min(9, (aA - grA - 30) / N));
  const allO = g(f, aA, 26, io), hiO = g(f, hA, 16);
  const hiTop = Math.min(...p.his), hiBot = Math.max(...p.his);
  const hiEnd = X(Math.max(...p.his.map((i) => p.rows[i].v)));
  const lab = (s: React.CSSProperties) => ({position: 'absolute' as const, ...F, whiteSpace: 'nowrap' as const, ...s});
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${z})`, transformOrigin: '50% 45%'}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}}>
        {p.rows.map((q, i) => {
          const s = g(f, grA + i * step + random(p.seed + i) * 4, 20, io);
          const isHi = p.his.includes(i);
          const colr = isHi && f >= hA ? T.accent : T.ink2;
          const dim = f >= hA && !isHi ? 0.35 + 0.65 * (1 - hiO) : 1;
          const w = (X(q.v) - XL) * s;
          return s > 0 ? <rect key={i} x={XL} y={Yc(i) - BH / 2} width={w} height={BH} rx={3} fill={colr} opacity={dim} /> : null;
        })}
        <line x1={X(p.base.v)} x2={X(p.base.v)} y1={YT - 24} y2={YT - 24 + (YB - YT + 18) * baseO} stroke={T.ink} strokeWidth={5} strokeLinecap="round" />
        <line x1={X(p.all.v)} x2={X(p.all.v)} y1={YT - 24} y2={YT - 24 + (YB - YT + 18) * allO} stroke={T.ink} strokeWidth={4} strokeDasharray="12 9" opacity={allO > 0 ? 1 : 0} />
        {/* 12/1 PD: 손 동그라미가 사이 회색 줄(금천)까지 감싸 '어느 막대가 어느 구?'(새 심사관 r18 못함) → 동그라미 빼고 줄 이름 */}
      </svg>
      {p.ticks.filter((t) => t !== p.base.v).map((t) => <div key={t} style={lab({left: X(t) - 70, top: YT - 70, width: 140, textAlign: 'center', fontWeight: 500, fontSize: 30, color: T.ink3, opacity: baseO})}>{t}%</div>)}
      <div style={lab({left: X(p.base.v) - 200, top: YT - 78, width: 400, textAlign: 'center', fontWeight: 700, fontSize: 34, color: T.ink, opacity: baseO})}>{p.base.text}</div>
      <div style={lab({left: X(p.all.v) + 18, top: Yc(hiBot + 2) - 10 + (1 - allO) * 10, fontWeight: 800, fontSize: 44, color: T.ink, opacity: allO})}>{p.all.text}</div>
      {/* 12/1 PD: 이름 — 24px 줄 간격이라 붙은 두 줄은 한 이름표로(새 심사관 r18 '글씨 작다'), 강조 셋 + 맨 아래 둘만 */}
      {[[[p.his[0]], p.rows[p.his[0]].name, true], [p.his.slice(1), p.his.slice(1).map((i) => p.rows[i].name).join('·'), true], [[N - 2, N - 1], p.rows[N - 2].name + '·' + p.rows[N - 1].name, false]].map(([ix, nm, hi]: any, k) => <div key={'n' + k} style={lab({left: XL - 330, top: (Yc(Math.min(...ix)) + Yc(Math.max(...ix))) / 2 - 20, width: 316, textAlign: 'right', fontWeight: 800, fontSize: 34, color: hi && f >= hA ? T.accent : T.ink2, opacity: g(f, grA + Math.min(...ix) * step, 20) * (!hi && f >= hA ? 0.35 + 0.65 * (1 - hiO) : 1)})}>{nm}</div>)}
      <div style={lab({left: X(p.all.v) + 24, top: (Yc(hiTop) + Yc(hiBot)) / 2 - 36, fontWeight: 800, fontSize: 54, color: T.accent, opacity: hiO})}>{p.hiText}</div>
    </div>
  );
};
