# gfx — 영상 그래프 공용 부품 (12/18 채택안)

규칙 근거는 `work/research/design_1218/tokens.md`에 있습니다. 렌더 전에 `work/gfxgate.py`가 막습니다(`lfrender.py`의 `gates()`에서 부릅니다).
흰 바탕을 씁니다. 카드·그림자·둥근 모서리는 없습니다. 주황 강조는 한 화면에 하나만, 나머지는 회색입니다. 막대는 0에서 시작합니다. 제목에는 결론 문장을 씁니다.

## 편에 넣는 법

장면 하나는 `kind: "gfx"`, `data: GfxSceneProps`로 씁니다. 컴포지션 tsx는 아래처럼 바꿉니다.

```tsx
import {GfxScene} from './parts/gfx';
const GfxK: React.FC<{s: CScene}> = ({s}) => <AbsoluteFill><GfxScene {...s.data} /><CapLift s={s} /></AbsoluteFill>;
const KIND = {..., gfx: GfxK};   // 옛 big·pair·rows·bars·lb·table·ask·list5 칸은 관문이 막는다
```

`Frame`은 `useCurrentFrame()`을 씁니다. 그래서 장면 `<Sequence>` 안에서 0부터 셉니다. 등장을 늦추려면 `start`(프레임 수)를 줍니다.

## props 꼴

```ts
GfxSceneProps = {
  orient?: 'h' | 'v',            // h 1920×1080(기본). v(쇼츠)는 안전 영역 맞춤 전이라 관문이 막는다
  title: string | string[],      // 결론 문장. 배열이면 줄을 직접 나눔(세로는 배열 권장)
  sub?: string | string[],       // 정의·단위·기간(쉼표로 잇고, 가운뎃점 사슬 금지)
  source?: string,               // '출처: '는 부품이 붙인다. ask만 비워도 됨
  brand?: string,                // 기본 '파이어맵'
  start?: number,
  chart: 'barh' | 'barv' | 'line' | 'list' | 'none' | 'ask',
  barh?: {rows: BarRow[], max, step, unit?, note?, grow?},   // 이름이 길 때
  barv?: {cols: BarRow[], max, step, unit?, note?, grow?},   // 시점 비교
  line?: LineProps,
  list?: {rows: ListRow[], head?: string[], nameW?: number, note?: string},
  none?: {value: string, label?: string, hl?: boolean},    // 카드 배치: 큰 결론 문장(84/800) → 부제 → 값(48/800 주황) + label. value 없으면 관문이 막음
  ask?: {hint?: string, n?: string | number},              // 장 카드 배치: 회색 'N장' → 주황 짧은 띠 → 질문(84/800, 2줄까지) → hint. n은 askChapters가 채움
}
ListRow = {name, value: string | string[], sub?, hl?}  // value가 배열이면 칸 대조(head에 칸 이름). 5줄 넘으면 값 34/800
                                                      // hl: 값 하나면 true(또는 1). 값 여럿이면 주황 칸 번호(0부터) — hl:true로 여러 칸 주황은 관문이 막음
BarRow = {name, sub?, v, label?, hl?, tone?}   // v ≥ 0, v ≤ max. label이 없으면 v+unit. hl=주황
LineProps = {
  x: {min, max, ticks: [{t, label}]},          // t는 숫자(예: 시작일부터 날 수)
  y: {max, step, unit?, ref?: {v, label}, min?, note?},  // y는 0부터. min≠0이면 note 필수(관문). ref = 점선 기준선
  series: [{name, end?, pts: [[t, v]], tone?: 'acc'|'g1'|'g2', width?, dy?}],  // 강조 선은 맨 뒤에
  shade?: {from, to, label?},                  // 계산값 구간 등
  annots?: [{t, v, text, dx?, dy?, dot?, hand?: 'circle'|'underline', r?, at?}],
  draw?: number,                               // 선 그리는 프레임 수(기본 40)
}
```

부품을 따로 조립할 때는 `<Frame ...><BarH .../><Annot x y text /></Frame>`처럼 씁니다. 이때 `Annot`은 화면 px 좌표를 받습니다.

## 꼴 고르기

| 하려는 말 | chart |
|---|---|
| 크기 비교, 이름이 김 | barh |
| 시점 비교 | barv |
| 흐름 | line |
| 숫자 몇 개 나열, 두 칸 대조(지번·연도) | list |
| 사실 한 문장(+값 하나) | none |
| 질문·장 카드·한 문장(값 없음) | ask |

큰 숫자 카드(big)는 쓰지 않습니다. 숫자 하나를 보여 줄 때는 none의 48/800 이름표를 쓰고, 제목 문장 안에 숫자를 넣습니다.
글자 크기는 props로 바꿀 수 없습니다. 관문이 `size`·`fontSize` 키를 막습니다.

## 줄 수와 넘침

- 글자 크기는 줄이지 않습니다. 줄이 많으면 간격만 그래프 칸(가로 화면 y 330~800, 제목·부제가 길면 더 아래에서 시작) 안으로 줄입니다. 800 아래는 롱폼 자막 상자(y 865~960)와 출처 자리라 비웁니다(tokens.ts `fitBarH`·`fitList`).
- barh: 간격 190에서 84까지(sub가 없으면 64까지) 줄어듭니다. 막대 굵기는 간격의 절반이고 최대 96입니다. 들어가는 줄 수는 sub가 있고 note도 있으면 3줄, sub만 있으면 4줄, sub가 없고 note가 있으면 4줄, 둘 다 없으면 5줄입니다.
- list: 간격 128(6줄 이상이면 96)에서 60까지 줄어듭니다. sub가 있으면 84까지만 줄어듭니다. 간격이 80보다 좁으면 값 글자가 48에서 34로 바뀝니다. 머리글·note가 있으면 8줄까지 들어갑니다.
- 그래도 넘치면 관문이 렌더 전에 막습니다. 이때는 장면을 둘로 나눕니다.
- 관문은 Pretendard로 글자 폭도 잽니다. 제목 60px와 부제가 1680px, 막대 이름이 500px, list 이름이 nameW−30을 넘으면 막습니다. 긴 제목은 배열로 줄을 나눕니다.
- 관문은 선 그래프의 주석 글자 자리가 그래프 칸 밖이나 자막 띠에 걸리는지도 봅니다.
- 선 끝 이름표는 겹치면 부품이 위아래로 자동으로 벌립니다.
- gfx 장면에서는 오른쪽 위 장 띠의 'N장'과 밑줄이 회색으로 바뀝니다. 편 tsx에 `<StripLayer st={p.strip} mute={gfxSpans(p.scenes)} />`를 씁니다.
- 막대의 시작값 키(min·base·domain…)는 barh·barv 안에서만 막습니다. 선 그래프의 x.min은 필수값입니다.

## 움직임

- 막대는 0에서 자랍니다(`grow` 프레임, 기본 20). 줄마다 6프레임씩 늦게 시작합니다. 값 글자는 막대가 다 자란 뒤 나옵니다.
- 선은 왼쪽에서 그려집니다(`draw` 프레임, 기본 40). 강조 선은 10프레임 늦게 시작합니다. 끝 이름표는 선이 끝날 때 나옵니다.
- list는 줄마다 6프레임 늦게 나타납니다(투명도만 바뀝니다).
- 주석은 지시선이나 손으로 그은 표시(`hand`)가 그어진 뒤 글이 나옵니다. 아래에서 밀려 올라오는 등장은 쓰지 않습니다.

## 견본과 확인

- props: `py -3.10 work/research/design_1218/build_gfx_props.py`로 만듭니다. `gfx_a(_v).json`, `gfx_b(_v).json`이 나오고, 값은 BD-1·LEV-1 원본과 맞춰 검사합니다.
- 스틸: `cd work/video && py -3.12 ../renderlock.py --label gfx -- node gfx_stills.mjs <out> <props.json>[:H|V][@frame] ...`
- 미리보기 입구는 `preview/entry.ts`(GfxH·GfxV)입니다. 본편 Root와 따로 둡니다.
- PIL 견본(`build_samples.py`)과의 차이: `py -3.10 work/research/design_1218/cmp_gfx.py`

## 카드 배치(ask·none, 12/18)

- ask·none은 Frame(왼쪽 위 제목 + 그래프 칸)을 쓰지 않고 `Card`로 그립니다. 제목 한 줄만 있고 아래가 비는 화면(LEV-1·BD-1 접촉 시트)을 없애려는 것입니다.
- 가로판: 자막 상자 위 칸(y 60~862) 세로 가운데, 왼쪽 x 120, 줄 폭 1560, keep-all 줄바꿈. 제목은 2줄까지(관문이 Pretendard로 잼).
- 주황은 하나: ask는 짧은 띠, none은 값. none에서 hl:false면 값이 잉크색이고 띠가 나옵니다.
- 장 번호: 편 컴포넌트에서 `askChapters(p.scenes, p.strip).map(...)` — 띠의 장 시작 프레임에서 시작하는 ask 장면에 `ask.n`을 채웁니다. BD1·LEV1에 들어가 있습니다.
- 관문이 막는 빈 화면: none인데 value 없음, list·barh·barv 행 0개, 점 2개 이상인 선이 없는 line.

