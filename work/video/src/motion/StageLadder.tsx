// 단계 계단(StageLadder) — MD-1 재건축 단계(2026-12-04 motion). TallyFrame 자식.
// 경쟁: 갈아탈ZIP c4W4O5SoEyk 237초(가로 상자 4칸, 지금 칸만 노랑, 아래 큰 글 단계 이름).
// 우리: 상자 대신 왼쪽 아래 → 오른쪽 위로 먹선 계단을 한 칸씩 그어 올라간다(대본 '계단을 밟아 올라갑니다').
// 줄마다 새 일 하나(U5): 계단 그어짐 → 말하는 단계 이름 밑줄 → 표시(13곳·3단지)가 위에서 떨어져 그 칸에 앉음 → 남은 칸 주황 테두리.
// 단계 이름·표시 글자는 전부 props(md1motion.py가 대본 화면 지시와 assert). 주황은 '지금 칸' 표시 하나 + 테두리 하나.
// 반복 방지: seed가 계단 높이·폭 흔들림을 바꾼다.
import React from 'react';
import {interpolate, useCurrentFrame, Easing, random} from 'remotion';
import {T, F, CL, HandCircle} from '../parts/fm';
import {HandUnderline} from '../parts/human';

export type StageLadderProps = {
  seed: string;
  steps: string[];                                         // 아래(첫 단계) → 위
  drawAt: number;                                          // 계단 그어지는 줄(-1 = 처음부터)
  under?: {step: number; at: number}[];                    // 말하는 단계 이름 밑줄
  marks?: {step: number; text: string; at: number; accent?: boolean}[];   // 칸 위 표시(손글씨 큰 글 + 아래 화살)
  hi?: {from: number; to: number; at: number} | null;     // 주황 테두리(여러 칸)
  beats: number[];
};

const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});

export const StageLadder: React.FC<StageLadderProps> = (p) => {
  const f = useCurrentFrame();
  const r = (k: string) => random(p.seed + k);
  const B = p.beats; const at = (x: number | undefined) => { if (x === undefined) return 1e9; if (x < 0) return -1e9; const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  const n = p.steps.length;
  const X0 = 170, X1 = 1750, YB = 800, YT = 330;   // 12/4: 바닥 880은 출처 줄과 겹침
  const tw = (X1 - X0) / n, rise = (YB - YT) / n;
  const step = p.steps.map((s, i) => ({s, x: X0 + i * tw, y: YB - (i + 1) * rise + (r('y' + i) - 0.5) * 10}));
  const dA = at(p.drawAt);
  const draw = p.drawAt < 0 ? 1 : g(f, dA, Math.max(40, (at(p.drawAt + 0.8) - dA)), io);
  // 계단 선: 바닥에서 시작해 칸마다 위로 올라가 오른쪽으로
  let d = `M${X0 - 40} ${YB}L${X0} ${YB}`;
  step.forEach((q) => { d += `L${q.x} ${q.y}L${q.x + tw} ${q.y}`; });
  const endF = (B[B.length - 1] ?? 0) + 160;
  const push = interpolate(f, [0, endF], [1, 1.035], CL);
  // 12/4 U5 11.5초: 밑줄만으론 화면이 안 바뀐다 → 말하는 칸(밑줄·표시·테두리)으로 카메라가 다가간다(1.00→1.10, 칸이 바뀌면 옮겨감)
  const foc: {a: number; x: number; y: number}[] = [...(p.under ?? []).map((u) => ({a: at(u.at), s: u.step})), ...(p.marks ?? []).map((m) => ({a: at(m.at), s: m.step})), ...(p.hi ? [{a: at(p.hi.at), s: (p.hi.from + p.hi.to) / 2}] : [])]
    .filter((o) => o.a > -1e8).sort((a, b) => a.a - b.a).map((o) => ({a: o.a, x: X0 + (o.s + 0.5) * tw, y: YB - (o.s + 1) * rise}));
  let fx = 960, fy = 560, zf = 0;
  foc.forEach((o, k) => { const e = g(f, o.a, 34, io); if (e <= 0) return; const px = k ? foc[k - 1].x : 960, py = k ? foc[k - 1].y : 560; fx = px + (o.x - px) * e; fy = py + (o.y - py) * e; if (!k) zf = e; });
  const zz = 1 + 0.1 * zf;
  const shown = (i: number) => p.drawAt < 0 ? 1 : g(f, dA + (i + 0.6) / n * Math.max(40, (at(p.drawAt + 0.8) - dA)), 12);
  const hi = p.hi; const hO = hi ? g(f, at(hi.at) + 4, 24, Easing.inOut(Easing.quad)) : 0;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `translate(${fx * (1 - zz)}px, ${fy * (1 - zz)}px) scale(${zz * push})`, transformOrigin: '0 0'}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        <path d={d} fill="none" stroke={T.ink} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        {hi ? (() => { const a = step[hi.from], b = step[hi.to]; const x0 = a.x - 10, x1 = b.x + tw + 10, y0 = b.y - 136, y1 = a.y + 22;
          return <path d={`M${x0} ${y1}L${x0} ${y0}L${x1} ${y0}L${x1} ${y1}Z`} fill="none" stroke={T.accent} strokeWidth={5} strokeLinejoin="round" strokeDasharray="1" pathLength={1} strokeDashoffset={1 - hO} />; })() : null}
      </svg>
      {/* 단계 이름 — 디딤판 위, 칸 폭 안에서 줄바꿈 */}
      {step.map((q, i) => <div key={i} style={{position: 'absolute', ...F, left: q.x + 6, top: q.y - 112, width: tw - 12, height: 90,   /* 12/4 심사 A·B: 글자가 선에 붙음 → 16px 띄움 */ display: 'flex', alignItems: 'flex-end', justifyContent: 'center', textAlign: 'center',
        fontWeight: 800, fontSize: 38, lineHeight: 1.12, color: T.ink, opacity: shown(i), wordBreak: 'keep-all'}}>{q.s}</div>)}
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        {(p.under ?? []).map((u, k) => { const q = step[u.step]; return <HandUnderline key={k} x={q.x + 18} y={q.y - 4} w={tw - 36} p={g(f, at(u.at) + 4, 18, io)} color={T.ink} seed={k + 3} stroke={7} />; })}
        {(p.marks ?? []).map((m, k) => { const q = step[m.step]; const a = at(m.at); const o = g(f, a + 20, 20, Easing.inOut(Easing.quad));
          return m.accent ? <HandCircle key={k} cx={q.x + tw / 2} cy={q.y - 64} rx={tw / 2 + 4} ry={62} p={o} color={T.accent} /> : null; })}
      </svg>
      {/* 표시 — 위에서 떨어져 그 칸 위에 앉는다, 화살은 칸 이름을 가리킴 */}
      {(p.marks ?? []).map((m, k) => { const q = step[m.step]; const a = at(m.at); const o = g(f, a + 4, 14, Easing.out(Easing.back(1.8)));
        const lift = 230 + (m.accent ? 40 : 0); const c = m.accent ? T.accent : T.ink2;
        return <div key={k} style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: q.x + tw / 2 - 200, top: q.y - lift - (1 - o) * 60, width: 400, textAlign: 'center', opacity: o}}>
          <div style={{fontWeight: 800, fontSize: m.accent ? 92 : 64, lineHeight: 1, color: c, letterSpacing: -2}}>{m.text}</div>
          <svg width={40} height={lift - (m.accent ? 92 : 64) - 100} style={{display: 'block', margin: '8px auto 0', overflow: 'visible'}}>
            <path d={`M20 0L20 ${lift - (m.accent ? 92 : 64) - 104}M8 ${lift - (m.accent ? 92 : 64) - 118}L20 ${lift - (m.accent ? 92 : 64) - 104}L32 ${lift - (m.accent ? 92 : 64) - 118}`} fill="none" stroke={c} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>; })}
    </div>
  );
};
