// BD-1 견본(12/18) 지도 계산 — parts/map.tsx와 같은 웹 메르카토르(타일 512px, MAP_SCALE 2)
import {MAP_SCALE, Cam} from '../parts/map';
export const mx = (lng: number) => (lng + 180) / 360;
export const my = (lat: number) => { const s = Math.sin((lat * Math.PI) / 180); return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
export const ilng = (x: number) => x * 360 - 180;
export const ilat = (y: number) => (360 / Math.PI) * Math.atan(Math.exp((0.5 - y) * 2 * Math.PI)) - 90;
// 화면 (px, py)에 (lng, lat)이 오도록 하는 카메라 중심
export const camFor = (lng: number, lat: number, zoom: number, px: number, py: number, W = 1920, H = 1080): Cam => {
  const ws = 512 * Math.pow(2, zoom) * MAP_SCALE;
  return {lng: ilng(mx(lng) - (px - W / 2) / ws), lat: ilat(my(lat) - (py - H / 2) / ws), zoom};
};
export const pathOf = (polys: number[][][], proj: (p: {lng: number; lat: number}) => {x: number; y: number}) =>
  polys.map((r) => r.map(([lng, lat], i) => { const q = proj({lng, lat}); return `${i ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`; }).join('') + 'Z').join('');

// 금액 표기 하나(12/18 고침): 만원 단위 정수 → '21억 8,500만 원' · '14억 9,000만 원' · '20억 원'. 카드·목록·그래프가 모두 이것만 쓴다.
export const won = (man: number) => { const e = Math.floor(man / 10000), r = man % 10000; return e ? (r ? `${e}억 ${r.toLocaleString('ko-KR')}만 원` : `${e}억 원`) : `${r.toLocaleString('ko-KR')}만 원`; };

// 지도 라벨 숨김(12/18 고침): 도로 이름은 한글이 비스듬한 길을 따라 뒤집혀 그려져(MapLibre 줄 배치) 견본 두 곳에서 깨졌다 → 도로 이름 층을 끈다.
// extra: 장면마다 출처 띠에 걸리는 라벨 층(예: 손품 화면의 호수 이름)을 더 끈다.
// 12/19 최소 글자 54px(B-61): 지도 타일 글자(동·길·물·건물 이름)는 2배 그려도 24~28px라 54px에 못 미친다 → 글자 층을 모두 끈다.
//   지도에서 이름이 필요한 곳(단지·역·학교·구역)은 우리 라벨(54px↑)로 쓴다.
export const hideAllText = async (m: any) => {
  for (const l of (m.getStyle()?.layers ?? [])) if (l.type === 'symbol' && m.getLayer(l.id)) m.setLayoutProperty(l.id, 'visibility', 'none');
  await new Promise<void>((r) => { m.once('idle', () => r()); m.triggerRepaint(); });
};
export const hideLabels = (extra: string[] = []) => async (m: any) => {
  for (const id of ['highway-name-major', 'highway-name-minor', 'highway-name-path', ...extra]) if (m.getLayer(id)) m.setLayoutProperty(id, 'visibility', 'none');
  // 물 이름은 한글 이름(name:ko)이 있을 때만 — 없으면 영어 OSM 이름('tiny fish pond')이 그대로 나왔다
  for (const id of ['water_name_point_label', 'water_name_line_label']) if (m.getLayer(id)) m.setLayoutProperty(id, 'text-field', ['coalesce', ['get', 'name:ko'], '']);
  await new Promise<void>((r) => { m.once('idle', () => r()); m.triggerRepaint(); });
};
