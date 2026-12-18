// BD-1 새 쇼츠(bd1s_v2, 12/18) 세로 견본 진입점 — 공용 Root.tsx를 건드리지 않는다. 정지 화면(still)만, 영상 렌더는 승인 뒤.
//   첫 1초: npx remotion still src/bd1shorts_index.ts BD1VOpen <out.png> --props=../research/cardshorts/bd1s_v2/props.json --frame=0
//   지도·손품: node scripts/maptiles.mjs serve 를 켠 뒤 BD1VMap·BD1VSonpum 을 --gl=angle 로
//   사진(public/bd1shorts/p01_saetbyeol_aerial.jpg)은 ep/BD-1/sample_1218/photos/p01을 1620px로 줄인 것(경기도뉴스포털 공공누리 제1유형, git 제외)
import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {VOpen, VMap, VSonpum, VW, VH} from './bd1shorts/Vert';

const C = (id: string, comp: React.FC<any>, key: string) => React.createElement(Composition as any, {
  id, component: (p: any) => React.createElement(comp, {d: p[key]}), fps: 30, width: VW, height: VH, durationInFrames: 30, defaultProps: {},
});
const Root: React.FC = () => React.createElement(React.Fragment, null,
  C('BD1VOpen', VOpen, 'open'), C('BD1VMap', VMap, 'map'), C('BD1VSonpum', VSonpum, 'sonpum'));
registerRoot(Root);
