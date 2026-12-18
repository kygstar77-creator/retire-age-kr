# gfx — 영상 그래프 공용 부품 (12/18 채택안)

규칙 근거는 `work/research/design_1218/tokens.md`에 있습니다. 렌더 전에 `work/gfxgate.py`가 막습니다(`lfrender.py`의 `gates()`에서 부릅니다).
흰 바탕을 씁니다. 카드·그림자·둥근 모서리는 없습니다. 주황 강조는 한 화면에 하나만, 나머지는 회색입니다. 막대는 0에서 시작합니다. 제목에는 결론 문장을 씁니다.

## 편에 넣는 법

장면 하나는 `kind: "gfx"`, `data: GfxSceneProps`로 씁니다. 컴포지션 tsx는 아래처럼 바꿉니다.

```tsx
import {GfxScene} from './parts/gfx';
const GfxK: React.FC<{s: CScene}> = ({s}) => <AbsoluteFill><GfxScene {...s.data} /><CapLift s={s} /></AbsoluteFill>;
const KIND = {..., gfx: GfxK};   // 옛 big·pair·rows·bars·lb·table 칸은 관문이 막는다
```

`Frame`은 `useCurrentFrame()`을 씁니다. 그래서 장면 `<Sequence>` 안에서 0부터 셉니다. 등장을 늦추려면 `start`(프레임 수)를 줍니다.

## props 꼴

```ts
GfxSceneProps = {
  orient?: 'h' | 'v',            // h 1920×1080(기본), v 1080×1920(쇼츠)
  title: string | string[],      // 결론 문장. 배열이면 줄을 직접 나눔(세로는 배열 권장)
  sub?: string | string[],       // 정의·단위·기간(쉼표로 잇고, 가운뎃점 사슬 금지)
  source: string,                // '출처: '는 부품이 붙인다
  brand?: string,                // 기본 '파이어맵'
  start?: number,
  chart: 'barh' | 'barv' | 'line',
  barh?: {rows: BarRow[], max, step, unit?, note?, grow?},   // 이름이 길 때
  barv?: {cols: BarRow[], max, step, unit?, note?, grow?},   // 시점 비교
  line?: LineProps,
}
BarRow = {name, sub?, v, label?, hl?, tone?}   // v ≥ 0, v ≤ max. label이 없으면 v+unit. hl=주황
LineProps = {
  x: {min, max, ticks: [{t, label}]},          // t는 숫자(예: 시작일부터 날 수)
  y: {max, step, unit?, ref?: {v, label}},     // y는 0부터. ref = 점선 기준선(예: 원금 1)
  series: [{name, end?, pts: [[t, v]], tone?: 'acc'|'g1'|'g2', width?, dy?}],  // 강조 선은 맨 뒤에
  shade?: {from, to, label?},                  // 계산값 구간 등
  annots?: [{t, v, text, dx?, dy?, dot?, hand?: 'circle'|'underline', r?, at?}],
  draw?: number,                               // 선 그리는 프레임 수(기본 40)
}
```

부품을 따로 조립할 때는 `<Frame ...><BarH .../><Annot x y text /></Frame>`처럼 씁니다. 이때 `Annot`은 화면 px 좌표를 받습니다.

## 움직임

- 막대는 0에서 자랍니다(`grow` 프레임, 기본 20). 줄마다 6프레임씩 늦게 시작합니다. 값 글자는 막대가 다 자란 뒤 나옵니다.
- 선은 왼쪽에서 그려집니다(`draw` 프레임, 기본 40). 강조 선은 10프레임 늦게 시작합니다. 끝 이름표는 선이 끝날 때 나옵니다.
- 주석은 지시선이나 손으로 그은 표시(`hand`)가 그어진 뒤 글이 나옵니다. 아래에서 밀려 올라오는 등장은 쓰지 않습니다.

## 견본과 확인

- props: `py -3.10 work/research/design_1218/build_gfx_props.py`로 만듭니다. `gfx_a(_v).json`, `gfx_b(_v).json`이 나오고, 값은 BD-1·LEV-1 원본과 맞춰 검사합니다.
- 스틸: `cd work/video && py -3.12 ../renderlock.py --label gfx -- node gfx_stills.mjs <out> <props.json>[:H|V][@frame] ...`
- 미리보기 입구는 `preview/entry.ts`(GfxH·GfxV)입니다. 본편 Root와 따로 둡니다.
- PIL 견본(`build_samples.py`)과의 차이: `py -3.10 work/research/design_1218/cmp_gfx.py`
