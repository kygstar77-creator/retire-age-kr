import React from 'react';
import {Composition} from 'remotion';
import {TallyFrame, TallyLine} from '../TallyFrame';
import {ZoomOutOpen, ZoomOutOpenProps} from '../ZoomOutOpen';
import type {RScene} from '../../R1';
import {DealDots, type DealDotsProps} from '../DealDots';
import {BundleDots, type BundleDotsProps} from '../BundleDots';
import {GapBars, type GapBarsProps} from '../GapBars';
import {EndFlip, type EndFlipProps} from '../EndFlip';
import {ChapterAsk, type ChapterAskProps} from '../ChapterAsk';
import {TallyCaption} from '../TallyFrame';
import {ReverseAsk, ReverseAskProps} from '../ReverseAsk';
import {BuyDateOpen, BuyDateOpenProps} from '../BuyDateOpen';
import {WaterfallPieces, WaterfallPiecesProps} from '../WaterfallPieces';
import {AsymClimb, AsymClimbProps} from '../AsymClimb';
import {StockShot, StockShotProps} from '../StockShot';
import {StepCliff, StepCliffProps} from '../StepCliff';
import {BuybackDays, BuybackDaysProps} from '../BuybackDays';
import {Series} from 'remotion';
import {FxDates, FxDatesProps} from '../FxDates';
import {tallyStarts} from '../TallyFrame';
import {HedgeFlip, HedgeFlipProps} from '../HedgeFlip';
import {EvenLadder, EvenLadderProps} from '../EvenLadder';
import {DaysBelow, DaysBelowProps} from '../DaysBelow';
import {EqStack, EqStackProps} from '../EqStack';
import {LoanSteps, LoanStepsProps} from '../LoanSteps';
import {BalancePath, BalancePathProps} from '../BalancePath';
import {EqRow, EqRowProps} from '../EqRow';
import {CapStop, CapStopProps} from '../CapStop';
import {MeanPull, MeanPullProps} from '../MeanPull';
import {PayBlocks, PayBlocksProps} from '../PayBlocks';
import {RaiseStairs, RaiseStairsProps} from '../RaiseStairs';
import {DaysOver, DaysOverProps} from '../DaysOver';
import {CrossOver, CrossOverProps} from '../CrossOver';
import {SameDirDots, SameDirDotsProps} from '../SameDirDots';
import {SumRace, SumRaceProps} from '../SumRace';
import {StackGrow, StackGrowProps} from '../StackGrow';
import {TileMap, type TileMapProps} from '../TileMap';
import {MonthGrid, type MonthGridProps} from '../MonthGrid';
import {StageLadder, type StageLadderProps} from '../StageLadder';
import {DongMap} from '../DongMap';
import {Flow3} from '../Flow3';
import {RiseOver, type RiseOverProps} from '../RiseOver';

type P = {scene: RScene; zoom: ZoomOutOpenProps};
const OpenZoom: React.FC<P> = ({scene, zoom}) => (
  <TallyFrame title={scene.title} sub={scene.sub} source={scene.source} chapter={scene.chapter} lines={scene.lines}>
    <ZoomOutOpen {...zoom} />
  </TallyFrame>
);

type P2 = {scene: RScene; rev: ReverseAskProps};
const M1Open: React.FC<P2> = ({scene, rev}) => (
  <TallyFrame title={scene.title} sub={scene.sub} source={scene.source} chapter={scene.chapter} lines={scene.lines}>
    <ReverseAsk {...rev} />
  </TallyFrame>
);

type P3 = {scene: RScene; open: BuyDateOpenProps};
const G1Open: React.FC<P3> = ({scene, open}) => (
  <TallyFrame title={scene.title} sub={scene.sub} source={scene.source} chapter={scene.chapter} lines={scene.lines}>
    <BuyDateOpen {...open} />
  </TallyFrame>
);

type P4 = {scene: RScene; wf: WaterfallPiecesProps};
const G1Waterfall: React.FC<P4> = ({scene, wf}) => (
  <TallyFrame title={scene.title} sub={scene.sub} source={scene.source} chapter={scene.chapter} lines={scene.lines}>
    <WaterfallPieces {...wf} />
  </TallyFrame>
);

type P5 = {scene: RScene; asym: AsymClimbProps};
const G1Asym: React.FC<P5> = ({scene, asym}) => (
  <TallyFrame title={scene.title} sub={scene.sub} source={scene.source} chapter={scene.chapter} lines={scene.lines}>
    <AsymClimb {...asym} />
  </TallyFrame>
);

type P6 = {shots: StockShotProps[]};
const StockReel: React.FC<P6> = ({shots}) => (
  <Series>{shots.map((sh, i) => <Series.Sequence key={i} durationInFrames={sh.dur}><StockShot {...sh} /></Series.Sequence>)}</Series>
);

type P7 = {scene: RScene; step: StepCliffProps};
const P1Step: React.FC<P7> = ({scene, step}) => (
  <TallyFrame title={scene.title} sub={scene.sub} source={scene.source} chapter={scene.chapter} lines={scene.lines}>
    <StepCliff {...step} />
  </TallyFrame>
);

type P8 = {scene: RScene; buy: BuybackDaysProps};
const W2Buy: React.FC<P8> = ({scene, buy}) => (
  <TallyFrame title={scene.title} sub={scene.sub} source={scene.source} chapter={scene.chapter} lines={scene.lines}>
    <BuybackDays {...buy} />
  </TallyFrame>
);

type P9 = {s1: RScene; s2: RScene; fx: Omit<FxDatesProps, 'phase'>};
const X1Fx: React.FC<P9> = ({s1, s2, fx}) => (
  <Series>
    <Series.Sequence durationInFrames={s1.frames}>
      <TallyFrame title={s1.title} sub={s1.sub} source={s1.source} chapter={s1.chapter} lines={s1.lines}><FxDates {...fx} phase="line" /></TallyFrame>
    </Series.Sequence>
    <Series.Sequence durationInFrames={s2.frames}>
      <TallyFrame title={s2.title} sub={s2.sub} source={s2.source} chapter={s2.chapter} lines={s2.lines}><FxDates {...fx} phase="bars" /></TallyFrame>
    </Series.Sequence>
  </Series>
);

// X-1 v3 새 장면 세 개(10/17 motion) — 질문 2 HedgeFlip · 질문 1 EvenLadder · 질문 5 DaysBelow
type V3S<D> = RScene & {data: D};
type P10 = {hedge: V3S<Omit<HedgeFlipProps, 'beats'>>; even: V3S<Omit<EvenLadderProps, 'beats'>>; below: V3S<Omit<DaysBelowProps, 'beats'>>};
const v3Frame = (s: RScene, child: React.ReactNode) => <TallyFrame title={s.title} sub={s.sub} source={s.source} chapter={s.chapter} lines={s.lines}>{child}</TallyFrame>;
const X1V3: React.FC<P10> = ({hedge, even, below}) => (
  <Series>
    <Series.Sequence durationInFrames={hedge.frames}>{v3Frame(hedge, <HedgeFlip {...hedge.data} beats={tallyStarts(hedge.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={even.frames}>{v3Frame(even, <EvenLadder {...even.data} beats={tallyStarts(even.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={below.frames}>{v3Frame(below, <DaysBelow {...below.data} beats={tallyStarts(below.lines)} />)}</Series.Sequence>
  </Series>
);

// H-2 5장 견본 방식 장면 셋(10/18 motion) — rule LoanSteps · cash EqStack · edge LoanSteps
type P11 = {rule: V3S<Omit<LoanStepsProps, 'beats'>>; cash: V3S<Omit<EqStackProps, 'beats'>>; edge: V3S<Omit<LoanStepsProps, 'beats'>>};
const H2Eq: React.FC<P11> = ({rule, cash, edge}) => (
  <Series>
    <Series.Sequence durationInFrames={rule.frames}>{v3Frame(rule, <LoanSteps {...rule.data} beats={tallyStarts(rule.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={cash.frames}>{v3Frame(cash, <EqStack {...cash.data} beats={tallyStarts(cash.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={edge.frames}>{v3Frame(edge, <LoanSteps {...edge.data} beats={tallyStarts(edge.lines)} />)}</Series.Sequence>
  </Series>
);

// C-2 '28년 통장 잔액' 선 그래프(10/19 벤치마크 지시) — BalancePath · 재료 ep/C-2/motion_preview/balprops.py
type P12 = {scene: RScene; data: BalancePathProps};
const C2Balance: React.FC<P12> = ({scene, data}) => v3Frame(scene, <BalancePath {...data} />);

// T-1 2장 가로식 장면 셋(10/19 motion) — ratio·year·gap EqRow · 재료 ep/T-1/motion_preview/rowprops.py
type P13 = {ratio: V3S<Omit<EqRowProps, 'beats'>>; year: V3S<Omit<EqRowProps, 'beats'>>; gap: V3S<Omit<EqRowProps, 'beats'>>};
const T1Row: React.FC<P13> = ({ratio, year, gap}) => (
  <Series>
    {[ratio, year, gap].map((s, i) => <Series.Sequence key={i} durationInFrames={s.frames}>{v3Frame(s, <EqRow {...s.data} beats={tallyStarts(s.lines)} />)}</Series.Sequence>)}
  </Series>
);

// P-3 가로식 장면 셋(10/27 motion) — calc·rise·mix EqRow plain · 재료 ep/P-3/motion_preview/rowprops.py
type P14 = {calc: V3S<Omit<EqRowProps, 'beats'>>; rise: V3S<Omit<EqRowProps, 'beats'>>; mix: V3S<Omit<EqRowProps, 'beats'>>};
const P3Row: React.FC<P14> = ({calc, rise, mix}) => (
  <Series>
    {[calc, rise, mix].map((s, i) => <Series.Sequence key={i} durationInFrames={s.frames}>{v3Frame(s, <EqRow {...s.data} beats={tallyStarts(s.lines)} />)}</Series.Sequence>)}
  </Series>
);

// N-3 움직이는 판 둘(10/29 motion) — cap CapStop(3장 연금 상한) · mean MeanPull(7장 평균 끌려감)
type P15 = {cap: V3S<Omit<CapStopProps, 'beats'>>; mean: V3S<Omit<MeanPullProps, 'beats'>>};
const N3Motion: React.FC<P15> = ({cap, mean}) => (
  <Series>
    <Series.Sequence durationInFrames={cap.frames}>{v3Frame(cap, <CapStop {...cap.data} beats={tallyStarts(cap.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={mean.frames}>{v3Frame(mean, <MeanPull {...mean.data} beats={tallyStarts(mean.lines)} />)}</Series.Sequence>
  </Series>
);

// N-3 움직이는 판 둘 더(11/1 motion) — blocks PayBlocks(3장 보험료·소득세 블록) · stairs RaiseStairs(5장 거꾸로 계단)
type P16 = {blocks: V3S<Omit<PayBlocksProps, 'beats'>>; stairs: V3S<Omit<RaiseStairsProps, 'beats'>>};
const N3Motion2: React.FC<P16> = ({blocks, stairs}) => (
  <Series>
    <Series.Sequence durationInFrames={blocks.frames}>{v3Frame(blocks, <PayBlocks {...blocks.data} beats={tallyStarts(blocks.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={stairs.frames}>{v3Frame(stairs, <RaiseStairs {...stairs.data} beats={tallyStarts(stairs.lines)} />)}</Series.Sequence>
  </Series>
);

// JT-1 받은 돈 합 경주(11/16 motion) — race SumRace
type P18 = {race: V3S<Omit<SumRaceProps, 'beats'>>; gap: V3S<Omit<SumRaceProps, 'beats'>>};
const JT1Motion: React.FC<P18> = ({race, gap}) => (
  <Series>
    <Series.Sequence durationInFrames={race.frames}>{v3Frame(race, <SumRace {...race.data} beats={tallyStarts(race.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={gap.frames}>{v3Frame(gap, <SumRace {...gap.data} beats={tallyStarts(gap.lines)} />)}</Series.Sequence>
  </Series>
);

// JT-1 4장 쌓이는 잔액(11/17 motion) — stack(쌓이는 것 5줄) · rate(이자 4줄)
type P19 = {stack: V3S<Omit<StackGrowProps, 'beats'>>; rate: V3S<Omit<StackGrowProps, 'beats'>>};
const JT1Stack: React.FC<P19> = ({stack, rate}) => (
  <Series>
    <Series.Sequence durationInFrames={stack.frames}>{v3Frame(stack, <StackGrow {...stack.data} beats={tallyStarts(stack.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={rate.frames}>{v3Frame(rate, <StackGrow {...rate.data} beats={tallyStarts(rate.lines)} />)}</Series.Sequence>
  </Series>
);

// K-1 움직이는 판 셋(11/3 motion) — over DaysOver · cross CrossOver · dots SameDirDots
type P17 = {over: V3S<Omit<DaysOverProps, 'beats'>>; cross: V3S<Omit<CrossOverProps, 'beats'>>; dots: V3S<Omit<SameDirDotsProps, 'beats'>>};
const K1Motion: React.FC<P17> = ({over, cross, dots}) => (
  <Series>
    <Series.Sequence durationInFrames={over.frames}>{v3Frame(over, <DaysOver {...over.data} beats={tallyStarts(over.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={cross.frames}>{v3Frame(cross, <CrossOver {...cross.data} beats={tallyStarts(cross.lines)} />)}</Series.Sequence>
    <Series.Sequence durationInFrames={dots.frames}>{v3Frame(dots, <SameDirDots {...dots.data} beats={tallyStarts(dots.lines)} />)}</Series.Sequence>
  </Series>
);

// 11/8 motion: TallyFrame 출처 위 작은 줄(cap) 잘림 시험 — 실제 편 props의 긴 줄을 넣고 줄마다 스틸
const CapFitTest: React.FC<{title: string; source: string; lines: TallyLine[]}> = ({title, source, lines}) => <TallyFrame title={title} source={source} lines={lines} />;

// H-6 은마 실거래 점 줄(11/20 motion) — 재료 ep/H-6/motion_preview/h6_motion.json(h6props.py)
type P20 = {deals: V3S<Omit<DealDotsProps, 'beats'>>};
type P21 = {gap: V3S<Omit<GapBarsProps, 'beats'>>};
const H6Gap: React.FC<P21> = ({gap}) => v3Frame(gap, <GapBars {...gap.data} beats={tallyStarts(gap.lines)} />);
type P22 = {ends: V3S<Omit<EndFlipProps, 'beats'>>};
const CC1Ends: React.FC<P22> = ({ends}) => v3Frame(ends, <EndFlip {...ends.data} beats={tallyStarts(ends.lines)} />);
type P23 = {cards: {data: ChapterAskProps; frames: number; lines: TallyLine[]}[]};
const CC1Asks: React.FC<P23> = ({cards}) => <Series>{cards.map((c, i) => <Series.Sequence key={i} durationInFrames={c.frames}><ChapterAsk {...c.data} /><TallyCaption lines={c.lines} /></Series.Sequence>)}</Series>;
const H6Deals: React.FC<P20> = ({deals}) => v3Frame(deals, <DealDots {...deals.data} beats={tallyStarts(deals.lines)} />);

// NDG-1 3장 묶음 점 그림(11/27 motion) — 재료 ep/NDG-1/motion_preview/ndg1_dots.json(ndg1props.py)
type P24 = {dots: V3S<Omit<BundleDotsProps, 'beats'>>};
const NDG1Dots: React.FC<P24> = ({dots}) => v3Frame(dots, <BundleDots {...dots.data} beats={tallyStarts(dots.lines)} />);

// MD-1 판 부품 셋(12/4 motion) — 재료 ep/MD-1/motion_preview/md1motion.py → _md1_<쓰임>.json {s: V3S}
type P25 = {part: 'tiles' | 'ladder' | 'rise'; s: V3S<any>};
const MD1Part: React.FC<P25> = ({part, s}) => v3Frame(s, part === 'tiles' ? <TileMap {...(s.data as TileMapProps)} beats={tallyStarts(s.lines)} /> : part === 'ladder' ? <StageLadder {...(s.data as StageLadderProps)} beats={tallyStarts(s.lines)} /> : <RiseOver {...(s.data as RiseOverProps)} beats={tallyStarts(s.lines)} />);

// SN-1 371칸 격자(12/6 motion) — 재료 ep/SN-1/motion_preview/sn1grid.py → _sn1_<쓰임>.json {s: V3S}
type P26 = {s: V3S<Omit<MonthGridProps, 'beats'>>};
const SN1Grid: React.FC<P26> = ({s}) => v3Frame(s, <MonthGrid {...s.data} beats={tallyStarts(s.lines)} />);

// BD-1 motion M1~M6(12/9 motion) — part 'dongmap' DongMap · 'flow3' Flow3, 재료 ep/BD-1/motion_preview/_bd1_<쓰임>.json
const BD1Part: React.FC<{s: any}> = ({s}) => v3Frame(s, s.data.part === 'flow3' ? <Flow3 {...s.data} beats={tallyStarts(s.lines)} /> : <DongMap {...s.data} beats={tallyStarts(s.lines)} />);

export const PreviewRoot: React.FC = () => (
  <>
  <Composition id="BD1Part" component={BD1Part as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P26).s.frames})} />
  <Composition id="SN1Grid" component={SN1Grid as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P26).s.frames})} />
  <Composition id="MD1Part" component={MD1Part as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P25).s.frames})} />
  <Composition id="NDG1Dots" component={NDG1Dots as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P24).dots.frames})} />
  <Composition id="OpenZoom" component={OpenZoom as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P).scene.frames})} />
  <Composition id="M1Open" component={M1Open as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P2).scene.frames})} />
  <Composition id="G1Open" component={G1Open as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P3).scene.frames})} />
  <Composition id="G1Waterfall" component={G1Waterfall as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P4).scene.frames})} />
  <Composition id="G1Asym" component={G1Asym as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P5).scene.frames})} />
  <Composition id="StockReel" component={StockReel as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P6).shots.reduce((a, b) => a + b.dur, 0)})} />
  <Composition id="P1Step" component={P1Step as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P7).scene.frames})} />
  <Composition id="W2Buy" component={W2Buy as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P8).scene.frames})} />
  <Composition id="X1Fx" component={X1Fx as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P9).s1.frames + (props as unknown as P9).s2.frames})} />
  <Composition id="X1V3" component={X1V3 as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P10; return {durationInFrames: q.hedge.frames + q.even.frames + q.below.frames}; }} />
  <Composition id="H2Eq" component={H2Eq as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P11; return {durationInFrames: q.rule.frames + q.cash.frames + q.edge.frames}; }} />
  <Composition id="C2Balance" component={C2Balance as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P12).scene.frames})} />
  <Composition id="T1Row" component={T1Row as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P13; return {durationInFrames: q.ratio.frames + q.year.frames + q.gap.frames}; }} />
  <Composition id="P3Row" component={P3Row as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P14; return {durationInFrames: q.calc.frames + q.rise.frames + q.mix.frames}; }} />
  <Composition id="N3Motion" component={N3Motion as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P15; return {durationInFrames: q.cap.frames + q.mean.frames}; }} />
  <Composition id="N3Motion2" component={N3Motion2 as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P16; return {durationInFrames: q.blocks.frames + q.stairs.frames}; }} />
  <Composition id="JT1Motion" component={JT1Motion as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P18; return {durationInFrames: q.race.frames + q.gap.frames}; }} />
  <Composition id="JT1Stack" component={JT1Stack as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P19; return {durationInFrames: q.stack.frames + q.rate.frames}; }} />
  <Composition id="K1Motion" component={K1Motion as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => { const q = props as unknown as P17; return {durationInFrames: q.over.frames + q.cross.frames + q.dots.frames}; }} />
  <Composition id="H6Deals" component={H6Deals as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P20).deals.frames})} />
  <Composition id="H6Gap" component={H6Gap as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P21).gap.frames})} />
  <Composition id="CC1Ends" component={CC1Ends as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P22).ends.frames})} />
  <Composition id="CC1Asks" component={CC1Asks as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: (props as unknown as P23).cards.reduce((a, c) => a + c.frames, 0)})} />
  <Composition id="CapFitTest" component={CapFitTest as unknown as React.FC<Record<string, unknown>>} durationInFrames={300} fps={30} width={1920} height={1080}
    defaultProps={{} as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: ((props as unknown as {lines: TallyLine[]}).lines).reduce((a, l) => a + l.frames, 0)})} />
  </>
);
