// BD-1 1단계 견본(12/18) 진입점 — 공용 Root.tsx를 건드리지 않는다.
//   카드: npx remotion still src/bd1s_index.ts BD1SCard3 <out.png> --props=../research/longform/ep/BD-1/sample_1218/data/bd1s_props.json --frame=70
//   지도: node scripts/maptiles.mjs serve 를 켠 뒤 still/render(--gl=angle)
import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {PairCard, DealsCard} from './bd1s/Cards';
import {Tour, TOUR_FRAMES} from './bd1s/Tour';
import {Sonpum, SONPUM_FRAMES} from './bd1s/Sonpum';

const C = (id: string, comp: React.FC<any>, key: string, frames: number) => React.createElement(Composition as any, {
  id, component: (p: any) => React.createElement(comp, {d: p[key]}), fps: 30, width: 1920, height: 1080, durationInFrames: frames, defaultProps: {},
});
const Root: React.FC = () => React.createElement(React.Fragment, null,
  C('BD1SCard3', PairCard, 'card3', 90), C('BD1SCard31', DealsCard, 'card31', 90),
  C('BD1STour', Tour, 'tour', TOUR_FRAMES), C('BD1SSonpum', Sonpum, 'sonpum', SONPUM_FRAMES));
registerRoot(Root);
