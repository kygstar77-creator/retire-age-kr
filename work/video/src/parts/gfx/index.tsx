// 영상 그래프 공용 부품(12/18 채택안). 사용법: README.md. 막는 규칙: work/gfxgate.py
import React from 'react';
import {Frame, FrameProps} from './Frame';
import {BarH, BarHProps, BarV, BarVProps} from './Bars';
import {Line, LineProps} from './Line';
import {List, ListProps, NoneProps, Card, AskProps} from './List';
export {Frame, Tx, useGfx} from './Frame';
export type {FrameProps} from './Frame';
export {BarH, BarV} from './Bars';
export type {BarHProps, BarVProps, BarRow} from './Bars';
export {Line, Annot} from './Line';
export {List, Card, AskCard} from './List';
export type {ListProps, ListRow, NoneProps, AskProps, CardProps, AskCardProps} from './List';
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
// ask·none은 Frame을 쓰지 않고 카드 배치(Card)로만 그린다. ask는 hint가 없으면 sub를 hint로.
const subTxt = (x?: string | string[]) => (Array.isArray(x) ? x.join(' ') : x);
export const GfxScene: React.FC<GfxSceneProps> = (p) => p.chart === 'ask'
  ? <Card kind="ask" title={p.title} hint={p.ask?.hint ?? subTxt(p.sub)} n={p.ask?.n} source={p.source} brand={p.brand} start={p.start} orient={p.orient} />
  : p.chart === 'none'
  ? <Card title={p.title} sub={p.sub} {...(p.none ?? {})} source={p.source} brand={p.brand} start={p.start} orient={p.orient} />
  : (
  <Frame {...p}>
    {p.chart === 'barh' && <BarH {...p.barh} />}
    {p.chart === 'barv' && <BarV {...p.barv} />}
    {p.chart === 'line' && <Line {...p.line} />}
    {p.chart === 'list' && <List {...p.list} />}
  </Frame>
);

// 장 카드 번호: 띠(strip)의 장 시작 프레임에서 시작하는 ask 장면에 ask.n을 채운다(이미 n이 있으면 그대로).
// 편 컴포넌트에서 p.scenes.map 대신 askChapters(p.scenes, p.strip).map — 줄 수·순서는 그대로다.
export const askChapters = <S extends {kind: string; frames: number; data?: any}>(scenes: S[], strip?: {chapters: {n: number | string}[]; starts: number[]} | null): S[] => {
  if (!strip) return scenes;
  let a = 0;
  return scenes.map((s) => {
    const at = a; a += s.frames;
    if (s.kind !== 'gfx' || s.data?.chart !== 'ask' || s.data?.ask?.n != null) return s;
    const k = strip.starts.indexOf(at);
    return k < 0 || !strip.chapters[k] ? s : {...s, data: {...s.data, ask: {...(s.data.ask ?? {}), n: strip.chapters[k].n}}};
  });
};
