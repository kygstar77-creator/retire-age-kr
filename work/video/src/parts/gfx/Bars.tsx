// 막대 두 가지. 모서리 각짐(0), 늘 0에서 시작(min을 받지 않는다), 격자는 한 방향만, 범례 없음(막대에 이름).
// 움직임: 막대가 0에서 자란다(줄마다 6프레임 늦게), 값 글자는 막대가 다 자란 뒤 나타난다.
import React from 'react';
import {C, Tone, fitBarH, prog, tone, GfxSample, useT} from './tokens';
import {Tx, useGfx} from './Frame';

export type BarRow = {name: string; sub?: string; v: number; label?: string; hl?: boolean; tone?: Tone};
const fmt = (r: BarRow, unit: string) => r.label ?? `${r.v}${unit}`;
const check = (rows: BarRow[], max: number) => {
  if (!(max > 0)) throw new Error('gfx 막대: max는 0보다 커야 한다');
  rows.forEach((r) => { if (r.v < 0) throw new Error(`gfx 막대: 음수 값(${r.name}) — 0 기준 막대로 그릴 수 없음`); });
};
const ticks = (max: number, step: number) => { const a: number[] = []; for (let g = 0; g <= max + 1e-9; g += step) a.push(+g.toFixed(6)); return a; };

export type BarHProps = {rows: BarRow[]; max: number; step: number; unit?: string; note?: string; grow?: number};
// 가로 막대: 이름이 길 때(Reuters: 글자를 돌리지 말고 가로 막대로)
export const BarH: React.FC<BarHProps> = ({rows, max, step, unit = '', note, grow = 20}) => {
  check(rows, max);
  const {lo, plot, orient, f, start} = useGfx(), Z = useT();
  const H = orient === 'h';
  // 값 글자가 막대 끝 오른쪽에 들어가게 (값 크기 − 48) × 5 만큼 막대 칸을 줄인다(옛 48px이면 0)
  const x0 = H ? plot.x0 + 520 : plot.x0, x1 = (H ? plot.x1 - 160 : plot.x1 - 170) - Math.round((Z.valueHl[0] - 48) * 5);
  const {top, pitch, bh, gap} = fitBarH(rows.length, !!note, orient, plot.y0, plot.y1, rows.some((r) => !!r.sub));   // 줄이 많으면 간격만 줄인다
  const first = top + 25 + pitch / 2;
  const bottom = first + (rows.length - 1) * pitch + bh / 2 + gap;
  const X = (v: number) => x0 + v / max * (x1 - x0);
  const tk = ticks(max, step);
  return (
    <g>
      {tk.map((g, i) => <g key={g}>
        <line x1={X(g)} y1={top} x2={X(g)} y2={bottom} stroke={g === 0 ? C.ink : C.grid} strokeWidth={g === 0 ? 2 : 1.5} />
        <Tx x={X(g)} y={top - 16} s={i === tk.length - 1 ? `${g}${unit}` : `${g}`} size={Z.axis[0]} w={Z.axis[1]} fill={C.tx2} a="ms" />
      </g>)}
      {rows.map((r, i) => {
        const yc = first + i * pitch, p = prog(f, start + 6 + i * 6, grow), q = prog(f, start + 6 + i * 6 + grow - 4, 8);
        const fill = r.tone ? tone(r.tone) : r.hl ? C.acc : C.g2, tcol = r.tone ? tone(r.tone) : r.hl ? C.acc : C.g1;
        return <g key={i}>
          <rect x={X(0)} y={yc - bh / 2} width={Math.max(0, X(r.v * p) - X(0))} height={bh} fill={fill} />
          {H ? <><Tx x={lo.L} y={r.sub ? yc - 8 - Math.round((Z.labelStrong[0] - 34) * 0.5) : yc} a={r.sub ? 'ls' : 'lm'} s={r.name} size={Z.labelStrong[0]} w={Z.labelStrong[1]} />
                 {r.sub && <Tx x={lo.L} y={yc + 34 + Math.round((Z.barSub[0] - 26) * 0.6)} s={r.sub} size={Z.barSub[0]} w={Z.barSub[1]} fill={C.tx2} />}</>
             : <Tx x={x0} y={yc - bh / 2 - 16} s={<>{r.name}{r.sub && <tspan fontSize={Z.barSub[0]} fontWeight={Z.barSub[1]} fill={C.tx2} dx={12}>{r.sub}</tspan>}</>}
                   size={Z.labelStrong[0]} w={Z.labelStrong[1]} />}
          <Tx x={X(r.v) + 18} y={yc} s={fmt(r, unit)} size={Z.valueHl[0]} w={Z.valueHl[1]} fill={tcol} a="lm" op={q} />
        </g>;
      })}
      {note && <g opacity={prog(f, start + 6 + rows.length * 6 + grow, 10)}>
        <path d={`M${x0} ${bottom + 50} V${bottom + 80 + (Z.note[0] - 24) / 2} H${x0 + 24}`} stroke={C.tx3} strokeWidth={1.5} fill="none" />
        <Tx x={x0 + 34} y={bottom + 80 + (Z.note[0] - 24) / 2} s={note} size={Z.note[0]} w={Z.note[1]} fill={C.tx3} a="lm" />
      </g>}
    </g>
  );
};

export type BarVProps = {cols: BarRow[]; max: number; step: number; unit?: string; note?: string; grow?: number};
// 세로 막대(시점 비교 등). 가로 격자만, y 글자는 왼쪽 밖, 맨 위 눈금에만 단위.
export const BarV: React.FC<BarVProps> = ({cols, max, step, unit = '', note, grow = 20}) => {
  check(cols, max);
  const {lo, plot, orient, f, start} = useGfx(), Z = useT();
  const H = orient === 'h';
  // 글자가 기본보다 크면(견본) 왼쪽 눈금 칸·아래 이름 칸·위 값 칸을 그만큼 넓힌다 — 기본 크기에선 0
  const x0 = plot.x0 + 80 + Math.round((Z.axis[0] - 24) * 3), x1 = H ? plot.x1 - 80 : plot.x1;
  const anySub = cols.some((c) => c.sub);
  // 12/19 코디(LEV-1 심사 '두 줄 제목 아래 막대가 얇은 띠, 15.1배가 0처럼 보임'): 가로판은 고정 여백 대신 남은 높이를 채운다.
  //   아래: 이름(58)·sub(54)·note(54) 글자 바닥을 자막 상자 위 끝(lo.capTop 862) − 6까지(gfxgate CAPTION_H와 같은 값).
  //   위: 가장 긴 막대의 값 글자 위 끝이 옛 자리(plot.y0 − 6)에 닿을 때까지 칸을 늘린다 — max 눈금이 그 위로 올라가도 눈금 글자는 plot.y0 + 24 아래.
  //   막대 높이는 값 그대로(축 0부터, 최소 높이를 주거나 늘리지 않는다). 작은 막대가 보이는 건 칸이 커져서다.
  const nameB = 18 + Math.round(Z.labelStrong[0] * 1.25), subB = 62 + Math.round((Z.labelStrong[0] - 34) * 1.2) + Math.round(Z.barSub[0] * 1.25), noteB = 70;
  const labB = anySub ? subB : nameB, fill = H && lo.capTop != null;
  const vmax = Math.max(...cols.map((c) => c.v), 1e-9), valTop = Math.round(Z.valueHl[0] * 0.75);   // 값 글자(기준선 ms) 위 끝까지
  const y1 = fill ? lo.capTop! - 6 - labB - (note ? noteB : 0)
                  : plot.y1 - (anySub ? 100 + (Z.barSub[0] - 26) : 62) - Math.round((Z.labelStrong[0] - 34) * 1.2) - (note ? 44 : 0);   // 이름·sub·note가 plot 안에 들어오게
  const top0 = plot.y0 - 6 + 16 + valTop;   // 가장 긴 막대 끝이 올 수 있는 가장 높은 자리
  const y0 = fill ? Math.max(plot.y0 + 24, y1 - (y1 - top0) * max / vmax) : plot.y0 + 40 + (Z.valueHl[0] - 48);
  const Y = (v: number) => y1 - v / max * (y1 - y0);
  const n = cols.length, slot = (x1 - x0) / n, bw = Math.min(H ? 200 : 180, slot * 0.56);
  const bare = !!React.useContext(GfxSample).noAxis;   // 견본 시트만
  const tk = bare ? [0] : ticks(max, step);
  return (
    <g>
      {tk.map((g, i) => <g key={g}>
        <line x1={x0} y1={Y(g)} x2={x1} y2={Y(g)} stroke={g === 0 ? C.ink : C.grid} strokeWidth={g === 0 ? 2 : 1.5} />
        {!bare && <Tx x={x0 - 16} y={Y(g)} s={i === tk.length - 1 ? `${g}${unit}` : `${g}`} size={Z.axis[0]} w={Z.axis[1]} fill={C.tx2} a="rm" />}
      </g>)}
      {cols.map((c, i) => {
        const cx = x0 + slot * (i + 0.5), p = prog(f, start + 6 + i * 6, grow), q = prog(f, start + 6 + i * 6 + grow - 4, 8);
        const fill = c.tone ? tone(c.tone) : c.hl ? C.acc : C.g2, tcol = c.tone ? tone(c.tone) : c.hl ? C.acc : C.g1;
        return <g key={i}>
          <rect x={cx - bw / 2} y={Y(c.v * p)} width={bw} height={Math.max(0, Y(0) - Y(c.v * p))} fill={fill} />
          <Tx x={cx} y={Y(c.v) - 16} s={fmt(c, unit)} size={Z.valueHl[0]} w={Z.valueHl[1]} fill={tcol} a="ms" op={q} />
          <Tx x={cx} y={y1 + 18} s={c.name} size={Z.labelStrong[0]} w={Z.labelStrong[1]} a="ma" />
          {c.sub && <Tx x={cx} y={y1 + 62 + Math.round((Z.labelStrong[0] - 34) * 1.2)} s={c.sub} size={Z.barSub[0]} w={Z.barSub[1]} fill={C.tx2} a="ma" />}
        </g>;
      })}
      {note && <Tx x={x0} y={fill ? y1 + labB + 58 : plot.y1 - 6} s={note} size={Z.note[0]} w={Z.note[1]} fill={C.tx3} op={prog(f, start + 6 + n * 6 + grow, 10)} />}
    </g>
  );
};
