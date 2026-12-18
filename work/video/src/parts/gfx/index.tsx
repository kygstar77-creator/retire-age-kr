// 영상 그래프 공용 부품(12/18 채택안). 사용법: README.md. 막는 규칙: work/gfxgate.py
import React from 'react';
import {Frame, FrameProps} from './Frame';
import {BarH, BarHProps, BarV, BarVProps} from './Bars';
import {Line, LineProps} from './Line';
import {List, ListProps, None, NoneProps, Ask, AskProps} from './List';
export {Frame, Tx, useGfx} from './Frame';
export type {FrameProps} from './Frame';
export {BarH, BarV} from './Bars';
export type {BarHProps, BarVProps, BarRow} from './Bars';
export {Line, Annot} from './Line';
export {List, None, Ask} from './List';
export type {ListProps, ListRow, NoneProps, AskProps} from './List';
export type {LineProps, LineSeries, AnnotProps} from './Line';
export {C, T, layout} from './tokens';

// 편 장면 목록에서 gfx 장면이 차지하는 프레임 구간 — ChapterStrip mute에 넘겨 띠의 주황을 회색으로
export const gfxSpans = (scenes: {kind: string; frames: number}[]): [number, number][] => {
  const out: [number, number][] = []; let a = 0;
  for (const s of scenes) { if (s.kind === 'gfx') out.push([a, a + s.frames]); a += s.frames; }
  return out;
};

// props 한 덩어리로 장면 하나: 편 props의 scenes[].data에 그대로 넣는다.
export type GfxSceneProps = Omit<FrameProps, 'children'> & (
  | {chart: 'barh'; barh: BarHProps}
  | {chart: 'barv'; barv: BarVProps}
  | {chart: 'line'; line: LineProps}
  | {chart: 'list'; list: ListProps}
  | {chart: 'none'; none?: NoneProps}
  | {chart: 'ask'; ask?: AskProps});
// ask의 hint는 부제 자리에 둔다(질문 바로 밑, 같은 30/400 회색)
export const GfxScene: React.FC<GfxSceneProps> = (p) => (
  <Frame {...p} sub={p.chart === 'ask' ? (p.sub ?? p.ask?.hint) : p.sub}>
    {p.chart === 'barh' && <BarH {...p.barh} />}
    {p.chart === 'barv' && <BarV {...p.barv} />}
    {p.chart === 'line' && <Line {...p.line} />}
    {p.chart === 'list' && <List {...p.list} />}
    {p.chart === 'none' && <None {...(p.none ?? {})} />}
  </Frame>
);
