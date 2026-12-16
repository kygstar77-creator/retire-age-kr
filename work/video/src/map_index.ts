// 지도 부품(parts/map.tsx) 진입점 — 공용 Root.tsx를 건드리지 않고 지도 장면만 따로 렌더·확인한다(2026-12-17).
// 렌더: node scripts/maptiles.mjs render src/map_index.ts MapMove <출력.mp4> [--props=<MapMoveData를 담은 {"data": ...} json>]
// props를 안 주면 견본(압구정 → 광명, 15초). 길이는 데이터에서 계산한다(mapMoveFrames).
import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {MapMove, MAP_SAMPLE, mapMoveFrames, MapMoveData} from './parts/map';

const FPS = 30;
const Root: React.FC = () => React.createElement(Composition as any, {
  id: 'MapMove', component: MapMove, fps: FPS, width: 1920, height: 1080, durationInFrames: mapMoveFrames(MAP_SAMPLE, FPS),
  defaultProps: {data: MAP_SAMPLE},
  calculateMetadata: ({props}: {props: {data: MapMoveData}}) => ({durationInFrames: mapMoveFrames(props.data, FPS)}),
});
registerRoot(Root);
