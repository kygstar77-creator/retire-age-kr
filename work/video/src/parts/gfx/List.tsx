// 그래프가 아닌 세 꼴 — 같은 틀·같은 토큰. 카드·둥근 모서리·큰 숫자(200px) 없음.
//  List: 이름(34/700 잉크) + 값(왼쪽 정렬), 줄 사이 1.5px 격자선. 값이 여럿이면 두 칸 이상 대조(지번 대조 등).
//  None: 결론 한 문장 + 값 이름표 하나. Ask와 같은 카드 배치(Card) — 큰 제목(84/800) → 부제 → 값(48/800 주황 하나) + label.
//  Ask : 장 카드·질문·한 문장 카드. Frame을 쓰지 않는 따로 배치(AskCard) — 작은 회색 'N장' → 주황 짧은 띠 → 큰 질문(120/800, 12/19 판 제목 103보다 크게 — none 카드 결론은 103) → hint.
//        보도 영상 섹션 카드처럼 화면 세로 가운데 근처, 왼쪽 정렬. '?' 장식·큰 물음표 없음.
// 움직임: 줄마다 6프레임 늦게 나타난다(밀려 올라오지 않음, 투명도만).
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, FONT, T, Orient, fitList, layout, lines, prog, useGfxFont, useT, GfxSample} from './tokens';
import {Tx, useGfx} from './Frame';

// hl: 값이 하나면 true. 값이 여럿(칸 대조)이면 주황으로 칠할 칸 번호(0부터) — 한 줄 안 두 값 주황은 gfxgate가 막는다(12/18)
export type ListRow = {name: string; value: string | string[]; sub?: string; hl?: boolean | number};
export type ListProps = {
  rows: ListRow[];
  head?: string[];       // 값 칸 머리글(두 칸 대조일 때 예: ['2023', '2025']). 이름 칸 머리글은 없음
  nameW?: number;        // 가로 화면 이름 칸 너비(기본 620)
  note?: string;
};
const vals = (r: ListRow) => (Array.isArray(r.value) ? r.value : [r.value]);

export const List: React.FC<ListProps> = ({rows, head, nameW = 620, note}) => {
  const {lo, plot, orient, f, start} = useGfx(), Z = useT(), fo = React.useContext(GfxSample).fit;
  const H = orient === 'h', n = rows.length, k = Math.max(1, ...rows.map((r) => vals(r).length));
  // 줄 수에 맞춰 간격을 plot 안으로 줄인다. 간격이 넉넉하면 값 48/800, 좁으면 34/800(글자 크기는 두 가지만)
  const {top, pitch, big} = fitList(n, !!head, !!note, rows.some((r) => r.sub), orient, plot.y0, plot.y1, fo);
  const vs = big ? Z.valueHl[0] : Z.labelStrong[0];
  const vx0 = H ? lo.L + nameW : lo.L, colW = (lo.R - vx0) / k;
  const op = (i: number) => prog(f, start + 4 + i * 6, 10);
  return (
    <g>
      {head && head.map((h, j) => <Tx key={'h' + j} x={vx0 + j * colW} y={plot.y0 + 30 + (Z.axis[0] - 24)} s={h} size={Z.axis[0]} w={Z.axis[1]} fill={C.tx2} a="ls" op={op(0)} />)}
      {head && <line x1={lo.L} y1={top} x2={lo.R} y2={top} stroke={C.ink} strokeWidth={2} opacity={op(0)} />}
      {rows.map((r, i) => {
        const y = top + i * pitch, mid = y + pitch / 2, o = op(i + 1);
        // 값 하나: hl이 참(true·1)이면 주황. 값 여럿: hl = 칸 번호(true면 모든 칸 — gfxgate가 막음)
        const vcol = (j: number) => ((vals(r).length > 1 ? r.hl === true || r.hl === j : !!r.hl) ? C.acc : C.ink);
        return <g key={i} opacity={o}>
          {H
            ? <>
                <Tx x={lo.L} y={r.sub ? mid - 8 - Math.round((Z.labelStrong[0] - 34) * 0.5) : mid} s={r.name} size={Z.labelStrong[0]} w={Z.labelStrong[1]} a={r.sub ? 'ls' : 'lm'} />
                {r.sub && <Tx x={lo.L} y={mid + 30 + Math.round((Z.axis[0] - 24) * 0.6)} s={r.sub} size={Z.axis[0]} w={500} fill={C.tx2} />}
                {vals(r).map((v, j) => <Tx key={j} x={vx0 + j * colW} y={mid} s={v} size={vs} w={800} fill={vcol(j)} a="lm" />)}
              </>
            : <>
                <Tx x={lo.L} y={y + 46} s={<>{r.name}{r.sub && <tspan fontSize={Z.axis[0]} fontWeight={500} fill={C.tx2} dx={12}>{r.sub}</tspan>}</>}
                    size={Z.labelStrong[0]} w={Z.labelStrong[1]} />
                {vals(r).map((v, j) => <Tx key={j} x={vx0 + j * colW} y={y + 46 + vs * 1.15} s={v} size={vs} w={800} fill={vcol(j)} />)}
              </>}
          <line x1={lo.L} y1={y + pitch} x2={lo.R} y2={y + pitch} stroke={C.grid} strokeWidth={1.5} />
        </g>;
      })}
      {note && <Tx x={lo.L} y={top + n * pitch + 56 + (Z.note[0] - 24) / 2} s={note} size={Z.note[0]} w={Z.note[1]} fill={C.tx3} op={op(n + 1)} />}
    </g>
  );
};

export type NoneProps = {value?: string; label?: string; hl?: boolean};   // value 48/800 하나 + 그 옆 설명. Card가 그린다

export type AskProps = {hint?: string; n?: string | number};   // hint: 질문 밑 한 줄(선택) · n: 장 번호(편에서 askChapters가 띠 장 시작에 맞춰 채운다)
export type CardProps = AskProps & NoneProps & {title: string | string[]; sub?: string | string[]; source?: string; brand?: string; start?: number; orient?: Orient};
export type AskCardProps = CardProps;
// 12/18 LEV-1·BD-1 접촉 시트: 왼쪽 위 제목 한 줄(+값 하나)만 두니 화면 아래 절반 넘게 비어 덜 만든 화면으로 보였다 → 섹션 카드 배치.
// ask: 작은 회색 'N장' → 주황 짧은 띠 → 큰 질문 → hint.  none: 큰 결론 문장 → 부제 → 값(주황 하나) + label. 값이 주황이면 띠는 그리지 않는다(화면당 주황 하나).
// 세로 가운데: 가로판은 자막 상자(y 865~) 위 칸 y 60~862의 가운데. 제목은 keep-all 줄바꿈(최대 2줄, gfxgate가 1560px로 잰다). 200px 큰 숫자 없음.
export const Card: React.FC<CardProps & {kind?: 'ask' | 'none'}> = ({title, hint, n, sub, value, label, hl = true, source, brand = '파이어맵', start = 0, orient = 'h', kind = 'none'}) => {
  useGfxFont();
  const f = useCurrentFrame(), lo = layout(orient), H = orient === 'h';
  const o = prog(f, start, 10), o2 = prog(f, start + 8, 10);
  const ch = n == null || n === '' ? '' : /장$/.test(String(n)) ? String(n) : `${n}장`;
  const src = source ? '출처: ' + source : '';
  const box = H ? {top: 60, height: 802} : {top: 288, height: 838};
  const mark = !(value && hl);
  const small = {fontSize: T.sub[0], fontWeight: T.sub[1], color: C.tx2, lineHeight: 1.35, wordBreak: 'keep-all' as const};
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <div style={{position: 'absolute', left: lo.L, width: T.askW[H ? 0 : 1], ...box, display: 'flex', flexDirection: 'column', justifyContent: 'center', fontFamily: FONT}}>
        <div style={{opacity: o}}>
          {ch && <div style={{fontSize: T.labelStrong[0], fontWeight: T.labelStrong[1], color: C.tx2, lineHeight: 1, marginBottom: 22}}>{ch}</div>}
          {mark && <div style={{width: 72, height: 10, background: C.acc, marginBottom: 40}} />}
          {/* 12/19: 장 카드(ask)는 화면에서 가장 큰 글자 T.ask 120, 결론 카드(none)는 판 제목과 같은 T.title 103 */}
          <div style={{fontSize: (kind === 'ask' ? T.ask : T.title)[0], fontWeight: (kind === 'ask' ? T.ask : T.title)[1], color: C.ink, lineHeight: 1.2, wordBreak: 'keep-all'}}>
            {lines(title).map((t, i) => <div key={i}>{t}</div>)}
          </div>
          {lines(sub).map((t, i) => <div key={i} style={{...small, marginTop: i ? 0 : 28}}>{t}</div>)}
        </div>
        {hint && <div style={{...small, opacity: o2, marginTop: 32}}>{hint}</div>}
        {value && <div style={{opacity: o2, marginTop: 56, display: 'flex', alignItems: 'baseline', gap: 24, flexWrap: 'wrap'}}>
          <span style={{fontSize: T.valueHl[0], fontWeight: T.valueHl[1], color: hl ? C.acc : C.ink, lineHeight: 1}}>{value}</span>
          {label && <span style={{...small}}>{label}</span>}
        </div>}
      </div>
      <svg width={lo.W} height={lo.H} viewBox={`0 0 ${lo.W} ${lo.H}`} style={{position: 'absolute', inset: 0}} opacity={o}>
        {src && <Tx x={lo.L} y={lo.srcY} s={src} size={T.source[0]} w={T.source[1]} fill={C.tx3} />}
        <Tx x={H ? lo.R : lo.L} y={H ? lo.srcY : lo.srcY - 40} s={brand} size={T.source[0]} w={700} fill={C.tx2} a={H ? 'rs' : 'ls'} />
      </svg>
    </AbsoluteFill>
  );
};
export const AskCard = Card;
