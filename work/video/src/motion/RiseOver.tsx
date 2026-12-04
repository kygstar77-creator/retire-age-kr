// 선 넘는 점(RiseOver) — MD-1 '㎡당 4천만 원'(2026-12-04 motion). TallyFrame 자식.
// 경쟁: 갈아탈ZIP c4W4O5SoEyk 307초(단지별 가로 막대 두 색) · 퇴근길 cl2jJIOdcuI 809초(결론 숫자 한 판).
// 우리: 칸(단지)마다 '그 전 1년' 점을 찍고, 기준선을 긋고, 점이 '최근 1년' 값으로 올라간다 — 옛 자리는 빈 동그라미로 남아 오른 몫이 선으로 보인다.
// 줄마다 새 일 하나(U5): ① 옛 점 떨어짐 ② 기준선 왼쪽부터 ③ 가장 높던 점 동그라미+이름표 ④ 모두 올라감 → 선 넘은 점만 주황·동그라미·이름표.
// 세로 축이 0부터가 아니다 → 아래 물결 끊김 표시 + 눈금 글자 늘 보임(11/1 교훈). 숫자는 전부 props(md1motion.py가 calc_out과 assert).
import React from 'react';
import {interpolate, useCurrentFrame, Easing, random} from 'remotion';
import {T, F, CL, HandCircle} from '../parts/fm';

export type RiseOverProps = {
  seed: string;
  ids: number[]; unit: string;                    // 가로 칸 이름(번호) + 뒤 말('단지')
  a: number[]; b: number[];                       // 그 전 1년 · 최근 1년(같은 순서)
  ymin: number; ymax: number; yticks: number[]; yname: string;
  dropAt: number;
  line: {v: number; text: string; at: number};
  top?: {i: number; text: string; at: number} | null;      // 옛 값 가장 높은 점
  riseAt: number;
  over: {i: number; text: string}[]; overAt: number;       // 선 넘은 점(주황)
  beats: number[];
};

const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});

export const RiseOver: React.FC<RiseOverProps> = (p) => {
  const f = useCurrentFrame();
  const r = (k: string) => random(p.seed + k);
  const B = p.beats; const at = (x: number | undefined) => { if (x === undefined) return 1e9; if (x < 0) return -1e9; const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  const X0 = 300 + Math.round(r('x') * 20), X1 = 1640, YT = 300, YB = 760;   // 12/4: 800은 단지 번호가 출처 줄에 붙음
  const n = p.ids.length; const cw = (X1 - X0) / n;
  const X = (k: number) => X0 + cw * (k + 0.5);
  const Y = (v: number) => YB - (v - p.ymin) / (p.ymax - p.ymin) * (YB - YT);
  const dA = at(p.dropAt), lA = at(p.line.at), tA = at(p.top?.at), rA = at(p.riseAt), oA = at(p.overAt);
  const base = p.dropAt < 0 ? 1 : g(f, dA, 12);
  const endF = (B[B.length - 1] ?? 0) + 160;
  const push = interpolate(f, [0, endF], [1, 1.035], CL);
  const lO = g(f, lA + 4, 30, io);
  const overSet = new Set(p.over.map((o) => o.i));
  const lab = (s: React.CSSProperties) => ({position: 'absolute' as const, ...F, whiteSpace: 'nowrap' as const, ...s});
  const rise = (k: number) => g(f, rA + 6 + k * 3 + r('d' + k) * 6, 26, io);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${push})`, transformOrigin: '50% 40%'}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        {p.yticks.map((t) => <line key={t} x1={X0} x2={X1} y1={Y(t)} y2={Y(t)} stroke={T.ink3} strokeOpacity={0.28 * base} strokeWidth={2} />)}
        <line x1={X0} x2={X1 + 20} y1={YB} y2={YB} stroke={T.ink} strokeWidth={4} opacity={base} />
        <path d={`M${X0} ${YB + 70}L${X0} ${YB + 40}l-14 -8l28 -12l-28 -12l14 -8L${X0} ${YT - 30}`} fill="none" stroke={T.ink} strokeWidth={4} opacity={base} />
        {/* 기준선 — 왼쪽부터 */}
        <line x1={X0} x2={X0 + (X1 + 20 - X0) * lO} y1={Y(p.line.v)} y2={Y(p.line.v)} stroke={T.ink} strokeWidth={5} strokeDasharray="16 10" />
        {/* 점: 옛 자리(빈 동그라미로 남음) → 새 자리 */}
        {p.ids.map((id, k) => {
          const s = p.dropAt < 0 ? 1 : g(f, dA + k * 4, 10, Easing.out(Easing.back(2)));
          if (s <= 0) return null;
          const u = rise(k); const ov = overSet.has(k); const oo = ov ? g(f, oA + 4, 12) : 0;
          const ya = Y(p.a[k]), yb = Y(p.b[k]); const y = ya + (yb - ya) * u;
          return <g key={id}>
            {u > 0 ? <line x1={X(k)} x2={X(k)} y1={ya} y2={y} stroke={ov ? T.accent : T.ink2} strokeWidth={5} opacity={0.75} /> : null}
            {u > 0 ? <circle cx={X(k)} cy={ya} r={11} fill="none" stroke={T.ink3} strokeWidth={4} /> : null}
            {/* 12/4 2차 심사 C: 오르기 전 '그 전 1년'을 꽉 찬 점으로 그리면 뒤에 남는 빈 동그라미와 뜻이 뒤바뀜 → 오르기 전엔 빈 동그라미 */}
            {u > 0 ? <circle cx={X(k)} cy={y} r={15 + 3 * oo} fill={ov && oo > 0 ? T.accent : u > 0.99 ? T.ink : T.ink2} /> : <circle cx={X(k)} cy={y - (1 - s) * 40} r={13} fill="none" stroke={T.ink2} strokeWidth={5} opacity={s} />}
          </g>;
        })}
        {p.top ? <HandCircle cx={X(p.top.i)} cy={Y(p.a[p.top.i])} rx={34} ry={30} p={g(f, tA + 4, 20, Easing.inOut(Easing.quad)) * (1 - g(f, rA, 10))} color={T.ink} /> : null}
        {p.over.map((o) => <HandCircle key={o.i} cx={X(o.i)} cy={Y(p.b[o.i])} rx={36} ry={32} p={g(f, oA + 10, 20, Easing.inOut(Easing.quad))} color={T.accent} />)}
      </svg>
      {p.yticks.map((t) => <div key={t} style={lab({left: X0 - 200, top: Y(t) - 23, width: 180, textAlign: 'right', fontWeight: 500, fontSize: 36, color: T.ink2, opacity: base})}>{t.toLocaleString('en-US')}</div>)}
      {p.ids.map((id, k) => <div key={id} style={lab({left: X(k) - 50, top: YB + 16, width: 100, textAlign: 'center', fontWeight: 800, fontSize: 40, color: overSet.has(k) && g(f, oA + 4, 12) > 0 ? T.accent : T.ink2, opacity: base})}>{id}</div>)}
      <div style={lab({left: X1 + 30, top: YB + 16, fontWeight: 700, fontSize: 40, color: T.ink2, opacity: base})}>{p.unit}</div>
      <div style={lab({left: X0 - 20, top: YT - 96, fontWeight: 700, fontSize: 42, color: T.ink2, opacity: base})}>{p.yname}</div>
      {/* 범례 — 빈 동그라미 = 그 전 1년, 찬 점 = 최근 1년(찬 점은 오를 때 나타남) */}
      <div style={lab({left: X1 - 560, top: YT - 92, width: 580, textAlign: 'right', fontWeight: 700, fontSize: 36, color: T.ink2, opacity: base, display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: 14})}>
        <svg width={30} height={30}><circle cx={15} cy={15} r={10} fill="none" stroke={T.ink2} strokeWidth={4} /></svg><span>그 전 1년</span>
        <span style={{display: 'inline-flex', alignItems: 'center', gap: 14, marginLeft: 18, opacity: g(f, rA, 12)}}><svg width={30} height={30}><circle cx={15} cy={15} r={12} fill={T.ink} /></svg><span>최근 1년</span></span>
      </div>
      <div style={lab({left: X1 - 420, top: Y(p.line.v) - 84, width: 440, textAlign: 'right', fontWeight: 800, fontSize: 48, color: T.ink, opacity: g(f, lA + 24, 12)})}>{p.line.text}</div>
      {p.top ? (() => { const o = g(f, tA + 10, 12) * (1 - g(f, rA, 10)); return <div style={lab({left: X(p.top.i) + 46, top: Y(p.a[p.top.i]) - 36, fontWeight: 800, fontSize: 54, color: T.ink, opacity: o})}>{p.top.text}</div>; })() : null}
      {/* 선 넘은 점 이름표 — 둘이면 왼쪽 것은 왼쪽으로, 오른쪽 것은 오른쪽으로 */}
      {p.over.map((o, j) => { const op = g(f, oA + 16, 12); const left = j === 0 && p.over.length > 1;
        return <div key={o.i} style={lab({left: left ? X(o.i) - 560 : X(o.i) + 50, width: 510, textAlign: left ? 'right' : 'left', top: Y(p.b[o.i]) - 118 - (1 - op) * 10, fontWeight: 800, fontSize: 56, color: T.accent, opacity: op})}>{o.text}</div>; })}
    </div>
  );
};
