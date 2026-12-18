import React from 'react';
import {Composition} from 'remotion';
import {GfxScene, GfxSceneProps} from '../index';
import {GfxSample} from '../tokens';

const demo: GfxSceneProps = {title: '', source: '', chart: 'barh', barh: {rows: [{name: 'a', v: 1, hl: true}], max: 2, step: 1}};
const C = GfxScene as unknown as React.FC<Record<string, unknown>>;
// 견본 시트(12/19 큰 글자 비교): props.sample = {titlePx, noAxis}, 나머지는 장면 data 그대로
const S: React.FC<Record<string, unknown>> = ({sample, ...p}) =>
  <GfxSample.Provider value={(sample ?? {}) as {titlePx?: number; noAxis?: boolean}}><C {...p} /></GfxSample.Provider>;
export const GfxPreviewRoot: React.FC = () => <>
  <Composition id="GfxH" component={C} durationInFrames={90} fps={30} width={1920} height={1080} defaultProps={demo as unknown as Record<string, unknown>} />
  <Composition id="GfxS" component={S} durationInFrames={900} fps={30} width={1920} height={1080} defaultProps={demo as unknown as Record<string, unknown>} />
  <Composition id="GfxV" component={C} durationInFrames={90} fps={30} width={1080} height={1920}
               defaultProps={{...demo, orient: 'v'} as unknown as Record<string, unknown>} />
</>;
