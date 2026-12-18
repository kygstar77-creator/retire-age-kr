// gfx 부품 미리보기 전용 입구(본편 Root와 따로 — 번들이 가볍다)
//   npx remotion still src/parts/gfx/preview/entry.ts GfxH <out.png> --props=<json> --frame=<n>
import {registerRoot} from 'remotion';
import {GfxPreviewRoot} from './Root';
registerRoot(GfxPreviewRoot);
