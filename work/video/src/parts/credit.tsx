// 사진 출처 한 줄(오른쪽 아래) — 12/19 BD-1 사진 장면: 15px 반투명 흰 글자가 밝은 사진(하늘·아파트 벽) 위에서 거의 안 보였다(BD-1/sheet_1218/live1219/BD1_8_90.png).
//   공공누리 제1유형은 출처 표시가 이용 조건이라 읽혀야 한다 → 어두운 띠 위 흰 글자.
//   띠 rgba(10,11,14,0.7): 흰 사진 위에서도 띠 색이 약 #545454 → 흰 글자 대비 약 7.6:1(WCAG AA 4.5:1 넘음), 검은 사진 위는 더 높다.
//   크기 22px = 출처 줄과 같은 예외(registry B-48: 경쟁 출처 줄 20~22px@1080, B-61 최소 54px의 예외). 모서리 각짐(gfx 토큰), 그림자 없음.
import React from 'react';
import {F} from './fm';

export const PhotoCredit: React.FC<{text?: string; right?: number; bottom?: number}> = ({text, right = 40, bottom = 18}) =>
  text ? <div style={{position: 'absolute', right, bottom, ...F, fontWeight: 500, fontSize: 22, lineHeight: 1.3, color: '#fff', background: 'rgba(10,11,14,0.7)', padding: '3px 12px', whiteSpace: 'nowrap'}}>{text}</div> : null;
