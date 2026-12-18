// 선 그래프 + 주석. 가로 격자만, 축선·눈금 없음(0 기준선만 진하게), 범례 없음(선 끝에 이름).
// 움직임: 선이 왼쪽에서 그려진다. 강조 선(acc)은 비교 선보다 늦게 끝난다. 주석은 지시선이 그어진 뒤 글이 나온다.
import React from 'react';
import {C, Tone, prog, tone, GfxSample, useT} from './tokens';
import {Tx, useGfx} from './Frame';

export type AnnotProps = {
  x: number; y: number;          // 가리키는 점(화면 px)
  text: string; dx?: number; dy?: number;   // 글 위치 = 점 + (dx, dy)
  dot?: boolean;
  hand?: 'circle' | 'underline'; r?: number; // 손으로 긋는 표시(선택)
  at?: number;                   // 장면 시작 뒤 몇 프레임에 그리기 시작
};
// 손으로 그은 듯한 동그라미: 한 바퀴 조금 넘게, 반지름이 살짝 흔들림(고정 씨앗이라 렌더마다 같음)
const handCircle = (x: number, y: number, r: number) => {
  const pts: string[] = [];
  for (let i = 0; i <= 44; i++) {
    const a = -Math.PI * 0.6 + i / 40 * Math.PI * 2, rr = r * (1 + 0.06 * Math.sin(i * 1.7) + 0.03 * Math.cos(i * 3.1));
    pts.push(`${(x + rr * 1.35 * Math.cos(a)).toFixed(1)} ${(y + rr * Math.sin(a)).toFixed(1)}`);
  }
  return 'M' + pts.join(' L');
};
export const Annot: React.FC<AnnotProps> = ({x, y, text, dx = 60, dy = -110, dot = true, hand, r = 40, at = 30}) => {
  const {f, start} = useGfx(), Z = useT();
  const p = prog(f, start + at, 12), q = prog(f, start + at + 10, 8);
  const ex = x + dx, ey = y + dy;
  return (
    <g>
      {dot && <circle cx={x} cy={y} r={7} fill={C.ink} opacity={q > 0 || p > 0 ? 1 : 0} />}
      {!hand && <line x1={x} y1={y - 10} x2={x + (dx) * p} y2={y - 10 + (dy + 10) * p} stroke={C.tx3} strokeWidth={1.5} />}
      {hand === 'circle' && <path d={handCircle(x, y, r)} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} stroke={C.acc} strokeWidth={4} fill="none" strokeLinecap="round" />}
      {hand === 'underline' && <path d={`M${x - r} ${y + 8} Q${x} ${y + 14} ${x + r} ${y + 6}`} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} stroke={C.acc} strokeWidth={4} fill="none" strokeLinecap="round" />}
      <Tx x={ex + 8} y={ey - 8} s={text} size={Z.note[0]} w={600} fill={C.ink} a="lm" op={q} />
    </g>
  );
};

export type LineSeries = {name: string; end?: string; pts: [number, number][]; tone?: Tone; width?: number; dy?: number};
export type LineProps = {
  x: {min: number; max: number; ticks: {t: number; label: string}[]};   // t: 날짜를 숫자로(예: 시작일부터 날 수)
  y: {max: number; step: number; unit?: string; ref?: {v: number; label: string};
      min?: number; note?: string};  // y는 0부터가 기본. min≠0이면 note(예: '세로축은 2,000부터')를 반드시 단다(gfxgate)
  series: LineSeries[];          // 뒤에 둘수록 위에 그려진다 → 강조 선을 맨 뒤에
  shade?: {from: number; to: number; label?: string; dash?: boolean};   // dash: 회색 칸에 점선 테두리(기본 끔 — 아직 오지 않은 기간 등)
  annots?: (Omit<AnnotProps, 'x' | 'y'> & {t: number; v: number})[];
  draw?: number;                 // 선 그리는 프레임 수(기본 40)
};
export const Line: React.FC<LineProps> = ({x, y, series, shade, annots = [], draw = 40}) => {
  const {plot, orient, f, start} = useGfx(), Z = useT();
  const H = orient === 'h';
  // 글자가 기본보다 크면(견본) 왼쪽 눈금 칸·오른쪽 끝 이름표 칸·아래 x 글자 칸을 넓힌다 — 기본 크기에선 0
  const ex = series.some((s) => s.end) ? Math.round((Z.endV[0] - 34) * 4) : 0;
  const x0 = plot.x0 + 80 + Math.round((Z.axis[0] - 24) * 3), x1 = (H ? plot.x1 - 280 : plot.x1 - 150) - ex, y0 = plot.y0, y1 = plot.y1 - Math.round((Z.axis[0] - 24) * 0.8);
  const X = (t: number) => x0 + (t - x.min) / (x.max - x.min) * (x1 - x0);
  const ymin = y.min ?? 0;
  const Y = (v: number) => y1 - (Math.min(Math.max(v, ymin), y.max) - ymin) / (y.max - ymin) * (y1 - y0);
  const bare = !!React.useContext(GfxSample).noAxis;   // 견본 시트만: 0 기준선만
  const grid: number[] = []; for (let g = ymin; g <= (bare ? ymin : y.max) + 1e-9; g += y.step) grid.push(+g.toFixed(6));
  const ref = y.ref;
  return (
    <g>
      {shade && <g>
        <rect x={X(shade.from)} y={y0 - 10} width={X(shade.to) - X(shade.from)} height={y1 - y0 + 10} fill={C.shade}
              {...(shade.dash ? {stroke: C.tx3, strokeWidth: 2, strokeDasharray: '9 7'} : {})} />
        {shade.label && <Tx x={X(shade.from) + 14} y={y0 + 8} s={shade.label} size={Z.shade[0]} w={Z.shade[1]} fill={C.tx2} a="la" />}
      </g>}
      {grid.filter((g) => !ref || Math.abs(g - ref.v) > 1e-9).map((g, i, a) => <g key={g}>
        <line x1={x0} y1={Y(g)} x2={x1} y2={Y(g)} stroke={g === 0 ? C.ink : C.grid} strokeWidth={g === 0 ? 2 : 1.5} />
        {!bare && <Tx x={x0 - 16} y={Y(g)} s={i === a.length - 1 && y.unit ? `${g}${y.unit}` : `${g}`} size={Z.axis[0]} w={Z.axis[1]} fill={C.tx2} a="rm" />}
      </g>)}
      {ref && <g>
        <line x1={x0} y1={Y(ref.v)} x2={x1} y2={Y(ref.v)} stroke={C.tx2} strokeWidth={2} strokeDasharray="9 7" />
        <Tx x={x0 - 16} y={Y(ref.v)} s={ref.label} size={Z.axis[0]} w={700} fill={C.ink} a="rm" />
      </g>}
      {ymin !== 0 && y.note && <Tx x={x1} y={y0 - 30} s={y.note} size={Z.shade[0]} w={Z.shade[1]} fill={C.tx3} a="rs" />}
      {x.ticks.map((k) => <Tx key={k.t} x={X(k.t)} y={y1 + 18} s={k.label} size={Z.axis[0]} w={Z.axis[1]} fill={C.tx2} a="ma" />)}
      {series.map((s, i) => {
        const hl = s.tone === 'acc', p = prog(f, start + 4 + (hl ? 10 : 0), draw);
        const d = 'M' + s.pts.map(([t, v]) => `${X(t).toFixed(1)} ${Y(v).toFixed(1)}`).join(' L');
        return <path key={i} d={d} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} fill="none" stroke={tone(s.tone)}
                     strokeWidth={s.width ?? (hl ? 5 : 3)} strokeLinejoin="round" strokeLinecap="round" />;
      })}
      {(() => {   // 끝 이름표가 겹치지 않게 위아래로 벌린다(간격 H 44 / V 66)
        // 12/19 코디(LEV-1 future 판): 이름표는 그 선의 마지막 점 옆. x축이 데이터보다 길면 선 끝에 붙인다.
        //   마지막 점이 x축 끝에서 이름표 간격(H 20 / V 14) 안이면 옛 자리(x축 끝) 그대로 — 선 끝 = x축 끝인 판은 결과가 같다.
        const gx = H ? 20 : 14, ax = (s: LineSeries) => { const e = X(s.pts[s.pts.length - 1][0]); return x1 - e <= gx ? x1 : e; };
        const es = series.filter((s) => s.end).map((s) => ({s, y: Y(s.pts[s.pts.length - 1][1]) + (s.dy ?? 0), ex: ax(s)})).sort((a, b) => a.y - b.y);
        const gap = (H ? 44 : 66) + (Z.endV[0] - 34);
        for (let i = 1; i < es.length; i++) if (es[i].y - es[i - 1].y < gap) es[i].y = es[i - 1].y + gap;
        const over = es.length ? es[es.length - 1].y - y1 : 0;
        if (over > 0) es.forEach((e) => { e.y -= over; });
        return es;
      })().map(({s, y: yy, ex}, i) => {
        const hl = s.tone === 'acc';
        const col = hl ? C.acc : C.g1, op = prog(f, start + 4 + (hl ? 10 : 0) + draw - 6, 10);
        return H
          ? <text key={i} x={ex + 20} y={yy} dominantBaseline="central" fontFamily="PDV, PD, sans-serif" opacity={op}>
              <tspan fontSize={Z.endV[0]} fontWeight={Z.endV[1]} fill={col}>{s.end}</tspan>
              <tspan fontSize={Z.endN[0]} fontWeight={Z.endN[1]} fill={C.tx2} dx={10}>{s.name}</tspan></text>
          : <g key={i} opacity={op}><Tx x={ex + 14} y={yy} s={s.end} size={Z.endV[0]} w={Z.endV[1]} fill={col} a="lm" />
              <Tx x={ex + 14} y={yy + 32} s={s.name} size={Z.endN[0] - 2} w={Z.endN[1]} fill={C.tx2} a="lm" /></g>;
      })}
      {annots.map((a, i) => <Annot key={i} {...a} x={X(a.t)} y={Y(a.v)} />)}
    </g>
  );
};
