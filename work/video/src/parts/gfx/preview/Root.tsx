import React from 'react';
import {Composition} from 'remotion';
import {GfxScene, GfxSceneProps} from '../index';

const demo: GfxSceneProps = {title: '제목', source: '출처', chart: 'barh', barh: {rows: [{name: 'a', v: 1, hl: true}], max: 2, step: 1}};
const C = GfxScene as unknown as React.FC<Record<string, unknown>>;
export const GfxPreviewRoot: React.FC = () => <>
  <Composition id="GfxH" component={C} durationInFrames={90} fps={30} width={1920} height={1080} defaultProps={demo as unknown as Record<string, unknown>} />
  <Composition id="GfxV" component={C} durationInFrames={90} fps={30} width={1080} height={1920}
               defaultProps={{...demo, orient: 'v'} as unknown as Record<string, unknown>} />
</>;
