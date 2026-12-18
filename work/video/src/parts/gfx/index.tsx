// 영상 그래프 공용 부품(12/18 채택안). 사용법: README.md. 막는 규칙: work/gfxgate.py
import React from 'react';
import {Frame, FrameProps} from './Frame';
import {BarH, BarHProps, BarV, BarVProps} from './Bars';
import {Line, LineProps} from './Line';
export {Frame, Tx, useGfx} from './Frame';
export type {FrameProps} from './Frame';
export {BarH, BarV} from './Bars';
export type {BarHProps, BarVProps, BarRow} from './Bars';
export {Line, Annot} from './Line';
export type {LineProps, LineSeries, AnnotProps} from './Line';
export {C, T, layout} from './tokens';

// props 한 덩어리로 장면 하나: 편 props의 scenes[].data에 그대로 넣는다.
export type GfxSceneProps = Omit<FrameProps, 'children'> & (
  | {chart: 'barh'; barh: BarHProps}
  | {chart: 'barv'; barv: BarVProps}
  | {chart: 'line'; line: LineProps});
export const GfxScene: React.FC<GfxSceneProps> = (p) => (
  <Frame {...p}>
    {p.chart === 'barh' && <BarH {...p.barh} />}
    {p.chart === 'barv' && <BarV {...p.barv} />}
    {p.chart === 'line' && <Line {...p.line} />}
  </Frame>
);
