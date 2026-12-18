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

export const LSonpum: React.FC<{s: CScene}> = ({s}) => {
  const {f, show} = useBeat(s); const d = s.data; const c = d.chart; const u = d.under;
  const x0 = 2010.11, x1 = 2027.0, W = 960, H = 290, L = 100;
  const X = (x: number) => L + ((x - x0) / (x1 - x0)) * W;
  const vmax = Math.max(...c.pts.map((p: number[]) => p[1])) * 1.08; const Y = (v: number) => H - (v / vmax) * H;
  const draw = interpolate(f, [4, 50], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const UH = 150; const UY = (p: number) => (-p) * UH;
  const end = c.pts[c.pts.length - 1]; const bo = show(0, 50);
  const panel = (x: number, w: number, ch: React.ReactNode) => <div style={{position: 'absolute', left: x, top: 56, width: w, height: 834, background: T.surface, borderRadius: 20}}>{ch}</div>;
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      {panel(32, 1148, <>
        <div style={{position: 'absolute', left: 40, top: 28, display: 'flex', alignItems: 'center', gap: 16}}>
          <div style={{...F, fontWeight: 700, fontSize: 56, color: T.ink}}>{d.name}</div>
          {d.tags.map((t: string) => <div key={t} style={{...F, fontWeight: 700, fontSize: 22, color: T.accent, background: BAND, borderRadius: 8, padding: '4px 14px'}}>{t}</div>)}
        </div>
        <div style={{position: 'absolute', left: 42, top: 108, ...F, fontWeight: 500, fontSize: 22, color: MUTE}}>{d.desc}</div>
        <div style={{position: 'absolute', left: 40, top: 142, display: 'flex', alignItems: 'baseline', gap: 12}}>
          <div style={{...F, fontWeight: 700, fontSize: 56, color: T.ink}}>{d.price}</div>
          <div style={{...F, fontWeight: 500, fontSize: 22, color: MUTE}}>{d.priceSub}</div>
        </div>
        <div style={{position: 'absolute', left: 40, top: 222, display: 'flex', gap: 8}}>
          {d.tabs.map((t: string, i: number) => <div key={t} style={{...F, fontWeight: 700, fontSize: 20, padding: '6px 18px', borderRadius: 19, background: i === d.tab ? T.ink : TRACK, color: i === d.tab ? '#fff' : T.ink2}}>{t}</div>)}
        </div>
        <div style={{position: 'absolute', right: 40, top: 232, ...F, fontWeight: 500, fontSize: 18, color: MUTE}}>{c.unit}</div>
        <svg width={1148} height={600} style={{position: 'absolute', left: 0, top: 280, overflow: 'visible'}}>
          <defs><clipPath id="sonclip"><rect x={0} y={-20} width={L + W * draw} height={600} /></clipPath></defs>
          <g opacity={bo}><rect x={X(c.band[0])} y={0} width={X(c.band[1]) - X(c.band[0])} height={H} fill={SOFTB} />
            <text x={(X(c.band[0]) + X(c.band[1])) / 2} y={30} textAnchor="middle" style={{...F, fontWeight: 700, fontSize: 26}} fill={DOWN}>{c.bandTxt}</text>
            <text x={(X(c.band[0]) + X(c.band[1])) / 2} y={58} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: 18}} fill={DOWN}>{c.bandSub}</text></g>
          <line x1={L} x2={L + W} y1={H} y2={H} stroke={T.ink} strokeWidth={2} />
          {c.xticks.map((y: number) => <text key={y} x={X(Math.max(y, x0))} y={H + 28} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: 18}} fill={MUTE}>{y}</text>)}
          <g clipPath="url(#sonclip)"><polyline points={c.pts.map((p: number[]) => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ')} fill="none" stroke={T.ink} strokeWidth={3} strokeLinejoin="round" /></g>
          <g opacity={show(0, 46)}><circle cx={X(end[0])} cy={Y(end[1])} r={8} fill={T.accent} /><text x={X(end[0]) + 14} y={Y(end[1]) + 9} style={{...F, fontWeight: 700, fontSize: 26}} fill={T.accent}>{c.end}</text></g>
          <g transform={`translate(0, ${H + 70})`}>
            <text x={40} y={0} style={{...F, fontWeight: 700, fontSize: 24}} fill={T.ink}>{u.title}</text>
            <text x={40 + 130} y={0} style={{...F, fontWeight: 500, fontSize: 18}} fill={MUTE}>{u.sub}</text>
            <g transform="translate(0, 30)" clipPath="url(#sonclip)">
              <polygon points={[`${L},0`, ...u.pts.map((p: number[]) => `${X(p[0]).toFixed(1)},${UY(p[1]).toFixed(1)}`), `${L + W},0`].join(' ')} fill="#cfe0fd" />
              <line x1={L} x2={L + W} y1={0} y2={0} stroke={T.ink} strokeWidth={2} />
            </g>
            <text x={X(u.lowAt) + 12} y={30 + UY(-0.817) + 6} style={{...F, fontWeight: 700, fontSize: 22}} fill={DOWN} opacity={bo}>{u.low}</text>
          </g>
        </svg>
      </>)}
      {panel(1212, 676, <div style={{position: 'absolute', left: 36, right: 36, top: 28}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
          <div style={{...F, fontWeight: 700, fontSize: 28, color: T.ink}}>{d.table.title}</div>
          <div style={{...F, fontWeight: 500, fontSize: 18, color: MUTE}}>{d.table.sub}</div>
        </div>
        <div style={{display: 'flex', marginTop: 18, ...F, fontWeight: 700, fontSize: 20}}>
          <div style={{width: 160}} />{d.table.cols.map((t: string, j: number) => <div key={t} style={{flex: 1, textAlign: 'right', color: j === 2 ? T.accent : T.ink2}}>{t}</div>)}
        </div>
        {d.table.rows.map((r: any) => <div key={r.k} style={{display: 'flex', alignItems: 'center', height: 48, borderTop: `1px solid ${T.line}`, ...F}}>
          <div style={{width: 160, fontWeight: 500, fontSize: 22, color: T.ink2}}>{r.k}</div>
          {r.v.map((t: string, j: number) => <div key={j} style={{flex: 1, textAlign: 'right', fontWeight: 700, fontSize: 22, color: r.x ? (j === 2 ? T.accent : T.rise) : t.startsWith('−') ? DOWN : T.rise}}>{t}</div>)}
        </div>)}
        <div style={{height: 2, background: T.line, marginTop: 18}} />
        {d.facts.map((x: any, i: number) => <div key={x.k} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: 64, opacity: x.at ? show(x.at, 0) : 1, ...F}}>
          <div style={{fontWeight: 500, fontSize: 22, color: MUTE}}>{x.k}</div>
          <div style={{fontWeight: 700, fontSize: 28, color: x.down ? DOWN : T.ink}}>{x.v}</div>
        </div>)}
      </div>)}
      <div style={{position: 'absolute', left: 32, top: 902, width: 1856, ...F, fontWeight: 500, fontSize: fit(d.source, 1856, 22, 16), color: MUTE, whiteSpace: 'nowrap'}}>{d.source}</div>
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};
