// 하락 점 그림(DrawDots) — NDX-1 '고점 되찾기까지 며칠'(2026-12-02 motion). DealDots(kind:'draw')로 불린다 — PD의 NDX1.tsx는 DealDots 하나만 붙임.
// 가로 = 고점에서 바닥까지 얼마나 빠졌나(%), 세로 = 고점에서 되찾기까지 며칠. 끝난 하락 점 + 주황 '지금' 점(세로 '?').
// 경쟁 16(7AM 5분 미국증시: 약세장 13번을 한 줄 막대, 2000년만 빨강) — 우리는 끝난 34번을 한 판에 점으로 다 찍고 '지금'을 그 위 한 점으로 놓는다.
// 쓰임 셋(intro·three·now)은 같은 점에 다른 일을 얹는다. 줄마다 새 일 하나(U5) — 박자는 props의 at(줄 번호, 소수 가능).
// 숫자·글자는 전부 props(ep/NDX-1/motion_preview/ndx1dots.py가 calc 출력과 assert). 주황은 '지금' 하나 + 그 줄의 답 하나만.
import React from 'react';
import {interpolate, useCurrentFrame, Easing, random} from 'remotion';
import {T, F, CL, HandCircle} from '../parts/fm';

export type DrawPt = {pk: string; dd: number; days: number};
export type DrawDotsProps = {
  kind: 'draw'; seed: string;
  pts: DrawPt[];
  now: {dd: number; days: number; text: string; q: string};
  xmin: number; xmax: number; xticks: number[]; xunit: string; xname: string;
  ymax: number; yticks: number[]; yunit: string; yname: string;
  dropAt: number;                                   // 점이 떨어지는 줄(-1 = 처음부터 있음)
  nowAt: number;                                    // 주황 지금 점
  hline?: {v: number; text: string; at: number} | null;          // 가로 기준선(1년) — 위 점은 옅게
  marks?: {i: number; text: string; at: number; pos?: 'left' | 'right' | 'up' | 'down'; dx?: number; dy?: number}[];  // dx·dy: 이름표만 옮김(12/2 2차 심사 '이름표 몰림·^와 붙음')  // 손 동그라미 + 이름표(pos 없으면 자동 — 12/2 심사: 이름표끼리 붙으면 자리를 props로 띄운다)
  upAt?: number;                                    // 축 밖(위) 점이 치솟는 줄
  dimAt?: number;                                   // 동그라미 안 친 점이 옅어지는 줄
  vline?: {v: number; text: string; at: number; side: 'right' | 'line'; textPos?: 'top' | 'bottom'} | null;   // 세로 선(−30% 오른쪽 칠 / 지금 세로선)
  big?: {at: number; text: string; pre?: string | null; accent?: boolean}[];   // 12/2 심사 '큰 숫자 없음' — 줄마다 판 빈자리에 큰 숫자 하나(다음 at에서 바뀜), pre는 그 위 작은 한 줄
  group?: {idx: number[]; at: number} | null;      // 강조 묶음
  range?: {lo: number; hi: number; mid: number; loText: string; hiText: string; midText: string; at: number; midAt: number} | null;
  beats: number[];
};

const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});

export const DrawDots: React.FC<DrawDotsProps> = (p) => {
  const f = useCurrentFrame();
  const r = (k: string) => random(p.seed + k);
  const B = p.beats; const at = (x: number | undefined) => { if (x === undefined) return 1e9; if (x < 0) return -1e9; /* 없음 = 안 옴, 음수 = 처음부터 */ const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  const X0 = 300 + Math.round(r('x') * 30), X1 = 1440, YT = 300, YB = 760;
  const X = (v: number) => X0 + (Math.min(v, p.xmax) - p.xmin) / (p.xmax - p.xmin) * (X1 - X0);
  const Y = (v: number) => YB - Math.min(v, p.ymax) / p.ymax * (YB - YT);
  const endF = (B[B.length - 1] ?? 0) + 160;
  const push = interpolate(f, [0, endF], [1, 1.03], CL);            // 5초 넘게 머무는 판 — 천천히 다가가기(U5)
  const dA = at(p.dropAt), nA = at(p.nowAt), hA = at(p.hline?.at), uA = at(p.upAt), mA = at(p.dimAt), vA = at(p.vline?.at), gA = at(p.group?.at), rA = at(p.range?.at), rmA = at(p.range?.midAt);
  const base = p.dropAt < 0 ? g(f, 0, 12) : 1;
  const order = p.pts.map((q, k) => ({k, d: q.pk})).sort((a, b) => (a.d < b.d ? -1 : 1)).map((o) => o.k);   // 날짜 순서로 떨어진다
  const gap = p.dropAt < 0 ? 0 : Math.max(2, (at(p.dropAt + 0.85) - dA) / p.pts.length) * (0.9 + r('sp') * 0.2);
  const rank: Record<number, number> = {}; order.forEach((k, j) => { rank[k] = j; });
  const marked = new Set((p.marks ?? []).map((m) => m.i));
  const grp = new Set(p.group?.idx ?? []);
  const dim = g(f, mA, 16), gO = g(f, gA, 16), hO = g(f, hA + 4, 30, io);
  const lab = (s: React.CSSProperties) => ({position: 'absolute' as const, ...F, whiteSpace: 'nowrap' as const, ...s});
  // 카메라: 지금 점이 나올 때 그쪽으로 살짝, 축 밖 점이 치솟을 때는 위로 여유(잘림 방지 — 축소)
  const zNow = g(f, nA, 30, io) * (1 - g(f, nA + 90, 40, io));
  const zUp = g(f, uA, 30, io);
  const z = push * (1 + 0.05 * zNow - 0.06 * zUp);
  const ox = X(p.now.dd) * zNow + 960 * (1 - zNow), oy = YT * zUp + Y(p.now.days) * zNow * (1 - zUp) + 540 * (1 - zNow) * (1 - zUp);
  const vx = p.vline ? X(p.vline.v) : 0;
  const vAcc = p.vline?.side === 'line';
  const nx = X(p.now.dd), ny = Y(p.now.days), nO = g(f, nA, 12, Easing.out(Easing.back(2)));
  const qO = g(f, nA + 18, 24, io);                                  // '?' 쪽으로 점선이 올라간다
  const rg = p.range;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `translate(${ox * (1 - z)}px, ${oy * (1 - z)}px) scale(${z})`, transformOrigin: '0 0'}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        {/* 축 — 바닥 선과 왼쪽 선만, 눈금 선은 옅게 */}
        {p.yticks.map((t) => <line key={t} x1={X0} x2={X1} y1={Y(t)} y2={Y(t)} stroke={T.ink3} strokeOpacity={t ? 0.3 * base : 0} strokeWidth={2} />)}
        <line x1={X0} x2={X1 + 30} y1={YB} y2={YB} stroke={T.ink} strokeWidth={4} opacity={base} />
        <line x1={X0} x2={X0} y1={YB} y2={YT - 30} stroke={T.ink} strokeWidth={4} opacity={base} />
        {/* −30% 오른쪽 칠(셋 다 여기) 또는 지금 세로선 */}
        {p.vline && !vAcc ? <rect x={vx} y={YT - 40} width={(X1 + 30 - vx) * g(f, vA, 30, io)} height={YB - YT + 40} fill={T.ink3} opacity={0.18} /> : null}
        {p.vline ? <line x1={vx} x2={vx} y1={YB} y2={YB - (YB - YT + 40) * g(f, vA, 26, io)} stroke={vAcc ? T.accent : T.ink} strokeWidth={vAcc ? 6 : 5} strokeDasharray={vAcc ? undefined : '14 10'} /> : null}
        {/* 1년 선 — 왼쪽부터 그어진다 */}
        {p.hline ? <line x1={X0} x2={X0 + (X1 - X0) * hO} y1={Y(p.hline.v)} y2={Y(p.hline.v)} stroke={T.ink} strokeWidth={5} strokeDasharray="16 10" /> : null}
        {/* 바닥이 비슷한 하락 — 가장 짧은·긴 날수 사이 세로 괄호, 한가운데 눈금 */}
        {rg ? <path d={`M${X1 + 14} ${Y(rg.lo)}h16V${Y(rg.hi)}h-16`} fill="none" stroke={T.ink} strokeWidth={6} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - g(f, rA, 24, io)} /> : null}
        {rg ? <line x1={X1 + 6} x2={X1 + 6 + 44 * g(f, rmA, 14)} y1={Y(rg.mid)} y2={Y(rg.mid)} stroke={T.accent} strokeWidth={8} strokeLinecap="round" opacity={g(f, rmA, 4)} /> : null}
        {/* 점 */}
        {p.pts.map((q, k) => {
          const s = p.dropAt < 0 ? base : g(f, dA + rank[k] * gap, 10, Easing.out(Easing.back(2)));
          if (s <= 0) return null;
          const over = q.days > p.ymax; const mk = marked.has(k); const inG = grp.has(k);
          const above = p.hline && q.days > p.hline.v ? hO : 0;
          let o = s * (1 - 0.6 * above);
          if (!mk) o *= 1 - 0.7 * dim;
          if (p.group) o *= inG ? 1 : 1 - 0.75 * gO;
          const rr = (mk ? 14 : 11) + (inG ? 3 * gO : 0);
          if (over) {   // 축 밖 — 위 가장자리에 붙어 있다가 치솟는다(꼬리 화살표)
            const up = g(f, uA, 30, io); const cy = YT - 30 - 60 * up;
            return <g key={k} opacity={o}>
              <line x1={X(q.dd)} x2={X(q.dd)} y1={YT - 30} y2={cy} stroke={T.ink} strokeWidth={4} strokeDasharray="8 8" opacity={up} />
              <path d={`M${X(q.dd) - 14} ${cy + 4}L${X(q.dd)} ${cy - 16}L${X(q.dd) + 14} ${cy + 4}`} fill="none" stroke={T.ink} strokeWidth={5} opacity={up} />
              <circle cx={X(q.dd)} cy={YT - 30 + (1 - s) * -40} r={rr} fill={T.ink} />
            </g>;
          }
          return <circle key={k} cx={X(q.dd)} cy={Y(q.days) - (1 - s) * 40} r={rr} fill={mk || inG ? T.ink : T.ink2} opacity={o} />;
        })}
        {(p.marks ?? []).map((m) => { const q = p.pts[m.i]; const over = q.days > p.ymax; const cy = over ? YT - 30 : Y(q.days);
          return <HandCircle key={m.i} cx={X(q.dd)} cy={cy} rx={36} ry={32} p={g(f, at(m.at) + 4, 20, Easing.inOut(Easing.quad))} color={T.ink} />; })}
        {/* 지금 — 주황 점, 위로 점선, 끝에 '?' */}
        <line x1={nx} x2={nx} y1={ny - 18} y2={ny - 18 - (ny - 18 - (YT + 10)) * qO} stroke={T.accent} strokeWidth={5} strokeDasharray="10 10" opacity={nO > 0 ? 1 : 0} />
        <circle cx={nx} cy={ny} r={21 * nO} fill={T.accent} />
        <circle cx={nx} cy={ny} r={21 + 28 * ((f - nA) % 45) / 45} fill="none" stroke={T.accent} strokeWidth={4} opacity={f > nA && f < nA + 135 ? 0.6 * (1 - ((f - nA) % 45) / 45) : 0} />
      </svg>
      {/* 눈금 글자 */}
      {/* 12/2 심사 '축 글자 작음' — 눈금 32→36, 축 이름 38→42 */}
      {p.yticks.map((t) => <div key={t} style={lab({left: X0 - 180, top: Y(t) - 23, width: 160, textAlign: 'right', fontWeight: 500, fontSize: 36, color: T.ink3, opacity: base})}>{t.toLocaleString('en-US')}{p.yunit}</div>)}
      {p.xticks.map((t) => <div key={t} style={lab({left: X(t) - 80, top: YB + 18, width: 160, textAlign: 'center', fontWeight: 500, fontSize: 36, color: T.ink3, opacity: base})}>−{t}{p.xunit}</div>)}
      <div style={lab({left: X0 - 20, top: YT - 110, fontWeight: 700, fontSize: 42, color: T.ink2, opacity: base})}>{p.yname}</div>
      <div style={lab({left: X1 + 40, top: YB + 16, fontWeight: 700, fontSize: 42, color: T.ink2, opacity: base})}>{p.xname} →</div>
      {p.hline ? <div style={lab({left: X0 + 18, top: Y(p.hline.v) - 62, fontWeight: 800, fontSize: 46, color: T.ink, opacity: g(f, hA + 20, 12)})}>{p.hline.text}</div> : null}
      {p.vline ? <div style={lab({left: vx + (vAcc ? 70 : 16), top: p.vline.textPos === 'bottom' ? YB - 66 : YT - 60, fontWeight: 800, fontSize: 44, color: vAcc ? T.accent : T.ink, opacity: g(f, vA + 14, 12)})}>{p.vline.text}</div> : null}
      {/* 이름표 — 동그라미 옆(pos: left 점 왼쪽 오른끝 맞춤 · right 점 오른쪽 · up 점 위 가운데) */}
      {(p.marks ?? []).map((m) => { const q = p.pts[m.i]; const over = q.days > p.ymax; const cy = over ? YT - 30 : Y(q.days); const pos = m.pos ?? (!over && X(q.dd) > 1150 ? 'left' : 'right'); const o = g(f, at(m.at) + 8, 12);
        const parts = m.text.split(' · '); const t1 = over ? parts.slice(0, 2).join(' · ') : m.text, t2 = over ? parts.slice(2).join(' · ') : '';
        const box0: React.CSSProperties = pos === 'left' ? {left: X(q.dd) - 600, width: 550, textAlign: 'right', top: cy - 36} : pos === 'up' ? {left: X(q.dd) - 300 + 60, width: 600, textAlign: 'center', top: cy - 120} : pos === 'down' ? {left: X(q.dd) - 300, width: 600, textAlign: 'center', top: cy + 44} : {left: X(q.dd) + 50, width: 550, textAlign: 'left', top: cy - 36};
        const box = {...box0, left: (box0.left as number) + (m.dx ?? 0), top: (box0.top as number) + (m.dy ?? 0)};
        return <div key={m.i} style={lab({...box, top: box.top + (1 - o) * 10, fontWeight: 800, fontSize: 56, color: T.ink, opacity: o})}>{t1}{t2 ? <div style={{fontSize: 46, color: T.ink2}}>{t2}</div> : null}</div>; })}
      {/* 큰 숫자 — 판 빈자리(가로 −20~−30%, 세로 400~800일 칸엔 점이 없다), 줄마다 하나 */}
      {(p.big ?? []).map((b, k, all) => { const a0 = at(b.at), a1 = k + 1 < all.length ? at(all[k + 1].at) : 1e9; const o = g(f, a0 + 6, 10) * (1 - g(f, a1, 8)); if (o <= 0) return null; const s = 0.86 + 0.14 * g(f, a0 + 6, 10, Easing.out(Easing.back(2.2)));
        return <div key={k} style={lab({left: 620, top: 290, width: 560, textAlign: 'center', opacity: o, transform: `scale(${s})`, transformOrigin: '50% 80%'})}>
          {b.pre ? <div style={{fontWeight: 800, fontSize: 58, color: T.ink, lineHeight: 1.1}}>{b.pre}</div> : <div style={{height: 64}} />}
          <div style={{fontWeight: 800, fontSize: 168, color: b.accent ? T.accent : T.ink, lineHeight: 1.0, letterSpacing: -4}}>{b.text}</div>
        </div>; })}
      {/* 지금 글자와 '?' */}
      <div style={lab({left: nx - 430, top: ny - 34, width: 400, textAlign: 'right', fontWeight: 800, fontSize: 52, color: T.accent, opacity: g(f, nA + 6, 12)})}>{p.now.text}</div>
      <div style={lab({left: nx - 60, top: YT - 70, width: 120, textAlign: 'center', fontWeight: 800, fontSize: 84, color: T.accent, opacity: g(f, nA + 36, 12), transform: `scale(${0.8 + 0.2 * g(f, nA + 36, 12)})`})}>{p.now.q}</div>
      {rg ? <>
        <div style={lab({left: X1 + 46, top: Y(rg.lo) - 24, fontWeight: 800, fontSize: 40, color: T.ink, opacity: g(f, rA + 10, 12)})}>{rg.loText}</div>
        <div style={lab({left: X1 + 46, top: Y(rg.hi) - 24, fontWeight: 800, fontSize: 40, color: T.ink, opacity: g(f, rA + 18, 12)})}>{rg.hiText}</div>
        <div style={lab({left: X1 + 62, top: Y(rg.mid) - 26, fontWeight: 800, fontSize: 46, color: T.accent, opacity: g(f, rmA + 6, 12)})}>{rg.midText}</div>
      </> : null}
    </div>
  );
};
