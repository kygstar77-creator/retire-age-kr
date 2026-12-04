// 번호 칸 지도(TileMap) — MD-1 목동 1~14단지(2026-12-04 motion). TallyFrame 자식.
// 경쟁: 갈아탈ZIP c4W4O5SoEyk 376초(아파트 아이콘 14개 중 6개만 파랑) · 고부자 4O6trzyjalI 9초(1~14단지 배치 그림) · 퇴근길 cl2jJIOdcuI 670초(14동 한 줄).
// 우리: 실제 지형·남의 배치도를 베끼지 않는다 — 번호만 있는 손그림 칸 두 줄(엇갈려 놓음). 칸마다 상태가 줄 박자(at)에 맞춰 바뀐다.
// 상태: '?'(번호는 왼쪽 위로) · 켜짐(주황 칠, 하나씩 차례로) · 회색 · 화살표(위·아래·옆) · 칸 아래 한 줄(tag).
// 오른쪽 빈자리에 큰 글 하나(big) — 줄마다 바뀜. 주황은 그 화면의 답(켜진 칸·큰 글 하나)만.
// 반복 방지: seed가 칸 크기·기울기·엇갈림을 바꾼다. 숫자·글자는 전부 props(ep/MD-1/motion_preview/md1motion.py가 calc·대본과 assert).
import React from 'react';
import {interpolate, useCurrentFrame, Easing, random} from 'remotion';
import {T, F, CL} from '../parts/fm';

export type TileStep = {at: number; ids: number[]; seq?: number; fill?: 'accent' | 'gray' | 'none'; arrow?: 'up' | 'down' | 'flat' | null; q?: boolean; tag?: string | null};
export type TileMapProps = {
  seed: string;
  ids: number[];                       // 칸 번호(1~14)
  unit: string;                        // 번호 뒤 말('단지') — 첫 칸에만 작게
  drawAt: number;                      // 칸 테두리가 그려지는 줄(-1 = 처음부터)
  steps: TileStep[];
  big?: {at: number; text: string; pre?: string | null; accent?: boolean}[];
  beats: number[];
};

const io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic);
const g = (f: number, a: number, d = 14, e = out) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: e});

// 손그림 사각형: 모서리 네 점을 seed로 조금씩 흔들고, 변 가운데를 살짝 휘게
const wobble = (x: number, y: number, w: number, h: number, r: (k: string) => number, k: string) => {
  const j = (s: string, m = 7) => (r(k + s) - 0.5) * m;
  const p = [[x + j('a'), y + j('b')], [x + w + j('c'), y + j('d')], [x + w + j('e'), y + h + j('f')], [x + j('g'), y + h + j('h')]];
  const mid = (a: number[], b: number[], s: string) => [(a[0] + b[0]) / 2 + j(s + 'x', 6), (a[1] + b[1]) / 2 + j(s + 'y', 6)];
  const m = [mid(p[0], p[1], '1'), mid(p[1], p[2], '2'), mid(p[2], p[3], '3'), mid(p[3], p[0], '4')];
  return `M${p[0][0]} ${p[0][1]}Q${m[0][0]} ${m[0][1]} ${p[1][0]} ${p[1][1]}Q${m[1][0]} ${m[1][1]} ${p[2][0]} ${p[2][1]}Q${m[2][0]} ${m[2][1]} ${p[3][0]} ${p[3][1]}Q${m[3][0]} ${m[3][1]} ${p[0][0]} ${p[0][1]}Z`;
};

export const TileMap: React.FC<TileMapProps> = (p) => {
  const f = useCurrentFrame();
  const r = (k: string) => random(p.seed + k);
  const B = p.beats; const at = (x: number | undefined) => { if (x === undefined) return 1e9; if (x < 0) return -1e9; const i = Math.floor(x); const a = B[i] ?? 1e9; const n = (B[i + 1] ?? a + 150) - a; return a + n * (x - i); };
  // 자리: 두 줄, 아랫줄은 반 칸 밀림(엇갈림) — 왼쪽 2/3, 오른쪽은 큰 글 자리
  // 12/4 첫 미리보기: 두 줄 세로 칸은 '카드'로 보임 → 세 줄 가로로 넓은 블록, 큰 글이 없으면 가운데
  const n = p.ids.length, rows = 3, per = Math.ceil(n / rows); const hasBig = (p.big ?? []).length > 0;
  const L = hasBig ? 120 : 260, R = hasBig ? 1250 : 1660, TW = (R - L) / (per + 0.5), gapX = 18;
  const offs = [0, 0.5, 0.18 + r('o2') * 0.15];
  const tiles = p.ids.map((id, k) => {
    const row = Math.floor(k / per), c = k - row * per;
    const w = TW - gapX - r('w' + k) * 30, h = 126 + r('h' + k) * 40;
    const x = L + c * TW + offs[row] * TW + r('ox' + k) * 8, y = 280 + row * 172 + (r('oy' + k) - 0.5) * 18;
    return {id, x, y, w, h, rot: (r('r' + k) - 0.5) * 9};   // 12/4 심사 B '반듯한 같은 칸 나열' → 기울기 ±4.5°
  });
  const endF = (B[B.length - 1] ?? 0) + 160;
  const push = interpolate(f, [0, endF], [1, 1.04], CL);
  const dA = at(p.drawAt);
  // 칸마다 지금 상태: 지난 steps를 차례로 덮어쓴다(seq면 칸마다 늦게)
  const state = (id: number) => {
    let fill = 'none', fillT = 0, arrow: string | null = null, arT = 0, q = false, qT = 0, tag: string | null = null, tagT = 0;
    p.steps.forEach((s) => {
      const k = s.ids.indexOf(id); if (k < 0) return;
      const t0 = at(s.at) + (s.seq ? k * s.seq : 0) + 6; if (f < t0) return;
      if (s.fill !== undefined) { fill = s.fill; fillT = t0; }
      if (s.arrow !== undefined) { arrow = s.arrow; arT = t0 + 8; }
      if (s.q !== undefined) { q = s.q; qT = t0; }
      if (s.tag !== undefined) { tag = s.tag; tagT = t0 + 4; }
    });
    return {fill, fillT, arrow, arT, q, qT, tag, tagT};
  };
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${push})`, transformOrigin: '36% 50%'}}>
      <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}>
        {tiles.map((t, k) => {
          const s = state(t.id); const draw = p.drawAt < 0 ? 1 : g(f, dA + k * 3, 18, io);
          const fo = s.fill === 'none' ? 0 : g(f, s.fillT, 10, Easing.out(Easing.back(1.6)));
          const d = wobble(t.x, t.y, t.w, t.h, r, 't' + k);
          return <g key={t.id} transform={`rotate(${t.rot} ${t.x + t.w / 2} ${t.y + t.h / 2})`}>
            {s.fill !== 'none' ? <path d={d} fill={s.fill === 'accent' ? T.accent : T.ink3} opacity={(s.fill === 'accent' ? 0.92 : 0.22) * fo} transform={`translate(${(t.x + t.w / 2) * (1 - fo)} ${(t.y + t.h / 2) * (1 - fo)}) scale(${fo || 0.001})`} /> : null}
            <path d={d} fill="none" stroke={T.ink} strokeWidth={4.5} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          </g>;
        })}
        {/* 화살표 — 칸 오른쪽 아래, 켜진 칸 위면 흰색 */}
        {tiles.map((t) => {
          const s = state(t.id); if (!s.arrow) return null; const o = g(f, s.arT, 10, io);
          const cx = t.x + t.w - 24, cy = t.y + t.h / 2; const c = s.fill === 'accent' ? '#fff' : s.arrow === 'down' ? T.ink2 : T.ink;   // 12/4: 칸 오른쪽 가운데, 번호는 왼쪽으로 비켜 남
          const pth = s.arrow === 'up' ? `M${cx} ${cy + 34}L${cx} ${cy - 34}M${cx - 15} ${cy - 17}L${cx} ${cy - 34}L${cx + 15} ${cy - 17}`
            : s.arrow === 'down' ? `M${cx} ${cy - 34}L${cx} ${cy + 34}M${cx - 15} ${cy + 17}L${cx} ${cy + 34}L${cx + 15} ${cy + 17}`
            : `M${cx - 22} ${cy}L${cx + 18} ${cy}M${cx + 2} ${cy - 15}L${cx + 18} ${cy}L${cx + 2} ${cy + 15}`;
          return <path key={t.id} d={pth} fill="none" stroke={c} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - o} />;
        })}
      </svg>
      {/* 번호·'?'·칸 아래 한 줄 */}
      {tiles.map((t, k) => {
        const s = state(t.id); const on = s.fill === 'accent'; const o = p.drawAt < 0 ? 1 : g(f, dA + k * 3 + 8, 12);
        const qo = s.q ? g(f, s.qT, 10) : 0; const ty = t.y + t.h / 2; const tx = t.x + t.w / 2 - (s.arrow ? (t.id >= 10 ? 40 : 26) * g(f, s.arT - 8, 10) : 0);
        const num = interpolate(qo, [0, 1], [1, 0.5]);
        return <React.Fragment key={t.id}>
          <div style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: interpolate(qo, [0, 1], [tx - 80, t.x + 14]), top: interpolate(qo, [0, 1], [ty - 52, t.y + 8]), width: interpolate(qo, [0, 1], [160, 80]), textAlign: qo > 0.5 ? 'left' : 'center',
            fontWeight: 800, fontSize: 84 * num, lineHeight: 1.18, color: on ? '#fff' : s.fill === 'gray' ? T.ink2 : T.ink, opacity: o, letterSpacing: -2}}>
            {t.id}{k === 0 && qo < 0.5 && !s.arrow ? <span style={{fontSize: 34, fontWeight: 700, marginLeft: 2}}>{p.unit}</span> : null}
          </div>
          {s.q ? <div style={{position: 'absolute', ...F, left: tx - 60, top: ty - 46, width: 120, textAlign: 'center', fontWeight: 800, fontSize: 96, lineHeight: 1, color: T.ink3, opacity: qo, transform: `scale(${0.7 + 0.3 * qo})`}}>?</div> : null}
          {s.tag ? <div style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: tx - 120, top: t.y + t.h + 10, width: 240, textAlign: 'center', fontWeight: 800, fontSize: 32, color: T.ink, opacity: g(f, s.tagT, 12)}}>{s.tag}</div> : null}
        </React.Fragment>;
      })}
      {/* 큰 글 — 오른쪽 빈자리, 줄마다 하나 */}
      {(p.big ?? []).map((b, k, all) => { const a0 = at(b.at), a1 = k + 1 < all.length ? at(all[k + 1].at) : 1e9; const o = g(f, a0 + 6, 10) * (1 - g(f, a1, 8)); if (o <= 0) return null; const sc = 0.86 + 0.14 * g(f, a0 + 6, 10, Easing.out(Easing.back(2.2)));
        return <div key={k} style={{position: 'absolute', ...F, whiteSpace: 'nowrap', left: 1300, top: 380, width: 520, textAlign: 'center', opacity: o, transform: `scale(${sc})`, transformOrigin: '50% 80%'}}>
          {b.pre ? <div style={{fontWeight: 800, fontSize: 56, color: T.ink, lineHeight: 1.15}}>{b.pre}</div> : <div style={{height: 64}} />}
          <div style={{fontWeight: 800, fontSize: Math.min(176, Math.floor(500 / [...b.text].reduce((a, c) => a + (/[ㄱ-힝→]/.test(c) ? 1 : /\s/.test(c) ? 0.3 : 0.62), 0))), color: b.accent ? T.accent : T.ink, lineHeight: 1.0, letterSpacing: -4}}>{b.text}</div>
        </div>; })}
    </div>
  );
};
