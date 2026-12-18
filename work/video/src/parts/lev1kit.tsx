// LEV-1 손품 화면(12/18) — 증권 앱식 종목 화면을 흉내 낸 자체 그림 하나만 남긴다(코디 12/18: 판 8 그대로 둠).
// 그래프 판은 전부 parts/gfx(GfxScene, kind "gfx")로 옮겼다. 글자는 전부 props(data)에서 온다: 이 파일엔 화면 글자를 박지 않는다.
// 재료 work/video/lev1.json ← ep/LEV-1/lev1props.py(+ lev1data.py B.sonpum). 로고·앱 이름·실제 앱 배치 복사 없음.
// 박자: facts[].at = 그 장면 안 몇 번째 말 줄에서 나오나. 자막은 TallyCaption(아래 56px) — 판은 y 890 위에서 끝난다.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {T, F, FONT_CSS, CL} from './fm';
import {TallyCaption, TallyLine} from '../motion/TallyFrame';

type CLine = {text: string; audio: string | null; frames: number; cap?: string | null};
type CScene = {kind: string; lines: CLine[]; frames: number; data: any};
const TRACK = '#f2f4f6', MUTE = T.ink3, DOWN = '#3182f6', BAND = '#fff1e8', SOFTB = '#eef4ff';
const out = Easing.out(Easing.cubic);
const starts = (ls: CLine[]) => { const o: number[] = []; let a = 0; for (const l of ls) { o.push(a); a += l.frames; } return o; };
const tl = (ls: CLine[]): TallyLine[] => ls.map(l => ({text: l.text.replace(/^"|"$/g, ''), frames: l.frames, cap: l.cap ?? null}));
const emW = (t: string) => [...(t || '')].reduce((a, c) => a + (/[\uAC00-\uD7A3]/.test(c) ? 1 : c === ' ' ? 0.28 : /[.,·:]/.test(c) ? 0.3 : /[A-Z]/.test(c) ? 0.68 : 0.6), 0);
const fit = (t: string, room: number, max: number, min = 18) => Math.max(min, Math.min(max, Math.floor(room / Math.max(0.5, emW(t)))));

const useBeat = (s: CScene) => {
  const f = useCurrentFrame(); const st = starts(s.lines);
  const at = (k = 0, late = 0) => (st[Math.min(Math.max(0, k), st.length - 1)] ?? 0) + (k > 0 ? 4 : 8) + late;
  const show = (k?: number, late = 0, d = 16) => interpolate(f, [at(k ?? 0, late), at(k ?? 0, late) + d], [0, 1], {...CL, easing: out});
  return {f, show, at};
};

// 12/19 최소 글자 54px(registry B-61, 코디 '정보를 빼지 말고 칸을 줄이거나 화면을 나눈다'): 한 화면에 다 넣던 걸 세 쪽으로 나눴다.
//   1쪽 종목 머리(이름·설명·가격·기간 탭) + 상장 이후 가격 그래프 · 2쪽 고점 대비 그래프 + 사실 넷 · 3쪽 기간별 수익률 표.
//   쪽은 말 줄 박자를 따른다: d.pages = 각 쪽이 시작하는 말 줄 번호(없으면 [0, 2, 3] — LEV-1 11장면: 2줄 '원금 회복', 3줄 '세 배가 붙거든요'부터 표).
//   글자는 모두 54px↑, 출처 한 줄만 예외(fit 22~16, B-61 예외 목록).
export const LSonpum: React.FC<{s: CScene}> = ({s}) => {
  const {f, show} = useBeat(s); const d = s.data; const c = d.chart; const u = d.under;
  const st = starts(s.lines); const pg: number[] = d.pages ?? [0, 2, 3];
  const pa = pg.map((k) => st[Math.min(k, st.length - 1)] ?? 0);
  const pageO = (i: number) => (i === 0 ? 1 : interpolate(f, [pa[i], pa[i] + 10], [0, 1], CL)) * (i + 1 < pa.length ? 1 - interpolate(f, [pa[i + 1], pa[i + 1] + 10], [0, 1], CL) : 1);
  const PW = 1856, PX = 48, S = 54;
  const x0 = 2010.11, x1 = 2027.0;
  // 1쪽 그래프
  const W = PW - PX * 2 - 250, H = 330, L = PX;
  const X = (x: number) => L + ((x - x0) / (x1 - x0)) * W;
  const vmax = Math.max(...c.pts.map((p: number[]) => p[1])) * 1.08; const Y = (v: number) => H - (v / vmax) * H;
  const draw = interpolate(f, [4, 50], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const end = c.pts[c.pts.length - 1]; const bo = show(0, 50);
  // 2쪽 그래프(왼쪽 860px, 오른쪽은 사실 넷 — '2021-11-19 → 2022-12-28'이 58px로 약 760px) — 그 쪽이 열릴 때 다시 그린다
  const UW = 860, UL = PX, UH = 440; const UX = (x: number) => UL + ((x - x0) / (x1 - x0)) * UW; const UY = (p: number) => (-p) * UH;
  const draw2 = interpolate(f, [pa[1] + 4, pa[1] + 44], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const page = (i: number, ch: React.ReactNode) => <div style={{position: 'absolute', inset: 0, opacity: pageO(i)}}>{ch}</div>;
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <div style={{position: 'absolute', left: 32, top: 56, width: PW, height: 834, background: T.surface, borderRadius: 20, overflow: 'hidden'}}>
        {page(0, <>
          <div style={{position: 'absolute', left: PX, top: 24, display: 'flex', alignItems: 'center', gap: 20}}>
            <div style={{...F, fontWeight: 700, fontSize: 72, lineHeight: 1.1, color: T.ink}}>{d.name}</div>
            {d.tags.map((t: string) => <div key={t} style={{...F, fontWeight: 700, fontSize: S, lineHeight: 1.2, color: T.accent, background: BAND, borderRadius: 10, padding: '0 18px'}}>{t}</div>)}
          </div>
          <div style={{position: 'absolute', left: PX, right: PX, top: 112, ...F, fontWeight: 500, fontSize: S, lineHeight: 1.2, color: MUTE, whiteSpace: 'nowrap'}}>{d.desc}</div>
          <div style={{position: 'absolute', left: PX, right: PX, top: 186, display: 'flex', alignItems: 'baseline', gap: 18}}>
            <div style={{...F, fontWeight: 700, fontSize: 72, color: T.ink}}>{d.price}</div>
            <div style={{...F, fontWeight: 500, fontSize: S, color: MUTE, whiteSpace: 'nowrap'}}>{d.priceSub}</div>
            <div style={{marginLeft: 'auto', ...F, fontWeight: 500, fontSize: S, color: MUTE, whiteSpace: 'nowrap'}}>{c.unit}</div>
          </div>
          <div style={{position: 'absolute', left: PX, top: 290, display: 'flex', gap: 12}}>
            {d.tabs.map((t: string, i: number) => <div key={t} style={{...F, fontWeight: 700, fontSize: S, lineHeight: 1.2, padding: '2px 26px', borderRadius: 40, background: i === d.tab ? T.ink : TRACK, color: i === d.tab ? '#fff' : T.ink2, whiteSpace: 'nowrap'}}>{t}</div>)}
          </div>
          <svg width={PW} height={H + 80} style={{position: 'absolute', left: 0, top: 410, overflow: 'visible'}}>
            <defs><clipPath id="sonclip"><rect x={0} y={-20} width={L + W * draw} height={H + 100} /></clipPath></defs>
            {/* 빠진 구간 띠 — 띠가 좁아(약 100px) 글자는 띠 왼쪽 빈 위쪽에 */}
            <g opacity={bo}><rect x={X(c.band[0])} y={0} width={X(c.band[1]) - X(c.band[0])} height={H} fill={SOFTB} />
              <text x={X(c.band[0]) - 16} y={50} textAnchor="end" style={{...F, fontWeight: 700, fontSize: 64}} fill={DOWN}>{c.bandTxt}</text>
              <text x={X(c.band[0]) - 16} y={116} textAnchor="end" style={{...F, fontWeight: 500, fontSize: S}} fill={DOWN}>{c.bandSub}</text></g>
            <line x1={L} x2={L + W} y1={H} y2={H} stroke={T.ink} strokeWidth={2} />
            {c.xticks.map((y: number, i: number) => <text key={y} x={X(Math.max(y, x0))} y={H + 62} textAnchor={i === 0 ? 'start' : 'middle'} style={{...F, fontWeight: 500, fontSize: S}} fill={MUTE}>{y}</text>)}
            <g clipPath="url(#sonclip)"><polyline points={c.pts.map((p: number[]) => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ')} fill="none" stroke={T.ink} strokeWidth={4} strokeLinejoin="round" /></g>
            <g opacity={show(0, 46)}><circle cx={X(end[0])} cy={Y(end[1])} r={10} fill={T.accent} /><text x={X(end[0]) + 18} y={Y(end[1]) + 19} style={{...F, fontWeight: 700, fontSize: S}} fill={T.accent}>{c.end}</text></g>
          </svg>
        </>)}
        {page(1, <>
          <div style={{position: 'absolute', left: PX, right: PX, top: 24, display: 'flex', alignItems: 'baseline', gap: 24, flexWrap: 'wrap'}}>
            <div style={{...F, fontWeight: 700, fontSize: S, lineHeight: 1.25, color: T.ink, whiteSpace: 'nowrap'}}>{u.title}</div>
            <div style={{...F, fontWeight: 500, fontSize: S, lineHeight: 1.25, color: MUTE, wordBreak: 'keep-all'}}>{u.sub}</div>
          </div>
          <svg width={UL + UW + 60} height={UH + 90} style={{position: 'absolute', left: 0, top: 150, overflow: 'visible'}}>
            <defs><clipPath id="sonclip2"><rect x={0} y={-20} width={UL + UW * draw2} height={UH + 120} /></clipPath></defs>
            <g clipPath="url(#sonclip2)">
              <polygon points={[`${UL},0`, ...u.pts.map((p: number[]) => `${UX(p[0]).toFixed(1)},${UY(p[1]).toFixed(1)}`), `${UL + UW},0`].join(' ')} fill="#cfe0fd" />
            </g>
            <line x1={UL} x2={UL + UW} y1={0} y2={0} stroke={T.ink} strokeWidth={2} />
            {c.xticks.filter((y: number, i: number, a: number[]) => i === a.length - 1 || UX(Math.max(a[i + 1], x0)) - UX(Math.max(y, x0)) >= 240 || i > 0).map((y: number, i: number) => <text key={y} x={UX(Math.max(y, x0))} y={UH + 70} textAnchor={y <= x0 ? 'start' : 'middle'} style={{...F, fontWeight: 500, fontSize: S}} fill={MUTE}>{y}</text>)}
            <g opacity={interpolate(f, [pa[1] + 40, pa[1] + 56], [0, 1], CL)}>
              <circle cx={UX(u.lowAt)} cy={UY(Math.min(...u.pts.map((p: number[]) => p[1])))} r={10} fill={DOWN} />
              <text x={UX(u.lowAt) - 20} y={UY(Math.min(...u.pts.map((p: number[]) => p[1]))) + 22} textAnchor="end" style={{...F, fontWeight: 700, fontSize: 64}} fill={DOWN}>{u.low}</text>
            </g>
          </svg>
          <div style={{position: 'absolute', left: UL + UW + 72, right: PX, top: 150, display: 'flex', flexDirection: 'column', gap: 18}}>
            {d.facts.map((x: any, i: number) => <div key={x.k} style={{borderTop: i ? `2px solid ${T.line}` : undefined, paddingTop: i ? 14 : 0, opacity: x.at ? show(x.at, 0) : 1, ...F}}>
              <div style={{fontWeight: 500, fontSize: S, lineHeight: 1.2, color: MUTE, wordBreak: 'keep-all'}}>{x.k}</div>
              <div style={{fontWeight: 700, fontSize: 58, lineHeight: 1.2, color: x.down ? DOWN : T.ink, whiteSpace: 'nowrap'}}>{x.v}</div>
            </div>)}
          </div>
        </>)}
        {page(2, <div style={{position: 'absolute', left: PX, right: PX, top: 24}}>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 28}}>
            <div style={{...F, fontWeight: 700, fontSize: S, color: T.ink, whiteSpace: 'nowrap'}}>{d.table.title}</div>
            <div style={{...F, fontWeight: 500, fontSize: S, color: MUTE, whiteSpace: 'nowrap'}}>{d.table.sub}</div>
          </div>
          <div style={{display: 'flex', marginTop: 28, ...F, fontWeight: 700, fontSize: S}}>
            <div style={{width: 360}} />{d.table.cols.map((t: string, j: number) => <div key={t} style={{flex: 1, textAlign: 'right', color: j === 2 ? T.accent : T.ink2}}>{t}</div>)}
          </div>
          {d.table.rows.map((r: any) => <div key={r.k} style={{display: 'flex', alignItems: 'center', height: 100, borderTop: `2px solid ${T.line}`, ...F}}>
            <div style={{width: 360, fontWeight: 500, fontSize: S, color: T.ink2, whiteSpace: 'nowrap'}}>{r.k}</div>
            {r.v.map((t: string, j: number) => <div key={j} style={{flex: 1, textAlign: 'right', fontWeight: 700, fontSize: 64, color: r.x ? (j === 2 ? T.accent : T.rise) : t.startsWith('−') ? DOWN : T.rise, whiteSpace: 'nowrap'}}>{t}</div>)}
          </div>)}
        </div>)}
      </div>
      <div style={{position: 'absolute', left: 32, top: 902, width: 1856, ...F, fontWeight: 500, fontSize: fit(d.source, 1856, 22, 16), color: MUTE, whiteSpace: 'nowrap'}}>{d.source}</div>
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};
