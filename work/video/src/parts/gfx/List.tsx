// 그래프가 아닌 세 꼴 — 같은 틀·같은 토큰. 카드·둥근 모서리·큰 숫자(200px) 없음.
//  List: 이름(34/700 잉크) + 값(왼쪽 정렬), 줄 사이 1.5px 격자선. 값이 여럿이면 두 칸 이상 대조(지번 대조 등).
//  None: 제목·부제만. 값 이름표 하나(48/800)는 선택.
//  Ask : 질문 장면. 질문은 Frame 제목 자리, hint는 부제 자리. '?' 장식·큰 물음표 없음.
// 움직임: 줄마다 6프레임 늦게 나타난다(밀려 올라오지 않음, 투명도만).
import React from 'react';
import {C, T, fitList, prog} from './tokens';
import {Tx, useGfx} from './Frame';

export type ListRow = {name: string; value: string | string[]; sub?: string; hl?: boolean};
export type ListProps = {
  rows: ListRow[];
  head?: string[];       // 값 칸 머리글(두 칸 대조일 때 예: ['2023', '2025']). 이름 칸 머리글은 없음
  nameW?: number;        // 가로 화면 이름 칸 너비(기본 620)
  note?: string;
};
const vals = (r: ListRow) => (Array.isArray(r.value) ? r.value : [r.value]);

export const List: React.FC<ListProps> = ({rows, head, nameW = 620, note}) => {
  const {lo, plot, orient, f, start} = useGfx();
  const H = orient === 'h', n = rows.length, k = Math.max(1, ...rows.map((r) => vals(r).length));
  // 줄 수에 맞춰 간격을 plot 안으로 줄인다. 간격이 넉넉하면 값 48/800, 좁으면 34/800(글자 크기는 두 가지만)
  const {top, pitch, big} = fitList(n, !!head, !!note, rows.some((r) => r.sub), orient, plot.y0, plot.y1);
  const vs = big ? T.valueHl[0] : T.labelStrong[0];
  const vx0 = H ? lo.L + nameW : lo.L, colW = (lo.R - vx0) / k;
  const op = (i: number) => prog(f, start + 4 + i * 6, 10);
  return (
    <g>
      {head && head.map((h, j) => <Tx key={'h' + j} x={vx0 + j * colW} y={plot.y0 + 30} s={h} size={T.axis[0]} w={T.axis[1]} fill={C.tx2} a="ls" op={op(0)} />)}
      {head && <line x1={lo.L} y1={top} x2={lo.R} y2={top} stroke={C.ink} strokeWidth={2} opacity={op(0)} />}
      {rows.map((r, i) => {
        const y = top + i * pitch, mid = y + pitch / 2, o = op(i + 1);
        const vcol = r.hl ? C.acc : C.ink;
        return <g key={i} opacity={o}>
          {H
            ? <>
                <Tx x={lo.L} y={r.sub ? mid - 8 : mid} s={r.name} size={T.labelStrong[0]} w={T.labelStrong[1]} a={r.sub ? 'ls' : 'lm'} />
                {r.sub && <Tx x={lo.L} y={mid + 30} s={r.sub} size={T.axis[0]} w={500} fill={C.tx2} />}
                {vals(r).map((v, j) => <Tx key={j} x={vx0 + j * colW} y={mid} s={v} size={vs} w={800} fill={vcol} a="lm" />)}
              </>
            : <>
                <Tx x={lo.L} y={y + 46} s={<>{r.name}{r.sub && <tspan fontSize={T.axis[0]} fontWeight={500} fill={C.tx2} dx={12}>{r.sub}</tspan>}</>}
                    size={T.labelStrong[0]} w={T.labelStrong[1]} />
                {vals(r).map((v, j) => <Tx key={j} x={vx0 + j * colW} y={y + 46 + vs * 1.15} s={v} size={vs} w={800} fill={vcol} />)}
              </>}
          <line x1={lo.L} y1={y + pitch} x2={lo.R} y2={y + pitch} stroke={C.grid} strokeWidth={1.5} />
        </g>;
      })}
      {note && <Tx x={lo.L} y={top + n * pitch + 56} s={note} size={T.note[0]} w={T.note[1]} fill={C.tx3} op={op(n + 1)} />}
    </g>
  );
};

export type NoneProps = {value?: string; label?: string; hl?: boolean};   // value 48/800 하나 + 그 옆 설명(선택)
export const None: React.FC<NoneProps> = ({value, label, hl = true}) => {
  const {lo, plot, f, start} = useGfx();
  if (!value) return null;
  const o = prog(f, start + 6, 10), y = plot.y0 + 60;
  return <g opacity={o}>
    <Tx x={lo.L} y={y} s={value} size={T.valueHl[0]} w={T.valueHl[1]} fill={hl ? C.acc : C.ink} a="lm" />
    {label && <Tx x={lo.L} y={y + 56} s={label} size={T.axis[0]} w={500} fill={C.tx2} a="lm" />}
  </g>;
};

export type AskProps = {hint?: string};   // 질문 밑 한 줄(선택). GfxScene이 부제 자리에 그린다 — 따로 그릴 것 없음
export const Ask: React.FC<AskProps> = () => null;
