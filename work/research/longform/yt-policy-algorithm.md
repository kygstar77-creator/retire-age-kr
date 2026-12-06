# 유튜브 정책·추천 시스템 조사 — 파이어맵 파이프라인 위험 지도

작성 2026-09-30. 모든 출처 접속일 2026-09-30.
방법: 유튜브 고객센터·블로그 원문을 curl로 받아 본문만 뽑아 `policy_raw/`에 저장(파일명 `a<answer번호>.txt`, 공식 한국어판은 `ko<번호>.txt`). 아래 인용은 그 파일에서 그대로 옮겼다. 영어판이 기준이다(한국어판 1311392 하단에 "AI 기술을 사용하여 번역된 콘텐츠가 포함되어 있을 수 있으며"라고 적혀 있다).
표기: **[1차]** 유튜브 자신(고객센터·공식 블로그·유튜브 직원 발언 원문), **[1차·간접]** 유튜브 직원 발언을 언론이 옮긴 것, **[2차]** 언론·업체 보도. 확인 못 한 것은 "확인 안 함".
범위 밖: 한국 자본시장법(유사투자자문업 등) 같은 국내 법규는 이 문서에서 다루지 않았다(확인 안 함).

---

## 0. 한 장 요약

### 가장 큰 위험 5개

| # | 위험 | 근거 문장(원문) | 우리 쪽 사실 |
|---|---|---|---|
| 1 | **카드 쇼츠 = 스팸 정책의 '예시' 한 축에 그대로 걸림** | 스팸 정책 "Automated or synthetic mass-production" 예: "Channels that use the exact same background music and repetitive AI generated imagery across many videos, with each video reading out an AI-generated script." | `cardshort.py`의 `music()`은 난수 없이 Cmaj7·Am7, 96bpm 고정이다. 길이가 같으면 **모든 카드 쇼츠 배경음이 같은 파일**이다. 틀은 2개(bars/rank)이고 하루 3편까지 올린다. |
| 2 | **롱폼 = "AI 페르소나가 금융 조언" 수익 창출 금지 항목과 겹칠 수 있음** | 수익 창출 정책 "AI Personas Related to Sensitive Topics": "any content that presents itself as a human expert providing advice to viewers on topics such as health, legal issues, finances, or politics … will not be allowed to monetize." 금지 예 "AI-generated podcast hosts offering financial guidance, investment tips, or wealth management advice" | 제미나이 TTS 목소리가 배당·ETF·연금 계산을 해설한다. 자동 루틴이 만들고 사람이 화면에 없다. 주 4편 계획. |
| 3 | **자동 생성 동네 쇼츠 = "templated storylines" 금지 문구에 해당할 수 있음** | 수익 창출 정책: "Image slideshows, templated storylines, or scrolling text with minimal or no narrative, commentary, or educational value", "Videos where characters are put in the same situation over and over again with the same outcome" | `tour.py`는 "동네 이름만 주면 한 동네를 통째로 만든다". Tour.tsx 장면 길이는 고정이고, 첫 문장이 "대신 둘러봐 드립니다. 오늘은 {구} {동}이에요."로 매번 같다. 목소리도 한 가지('Charon')다. series-plan.md 204행이 이미 같은 위험을 적어 두었다. |
| 4 | **채널 단위로 판정된다 — 쇼츠가 롱폼 수익화까지 막는다** | "Our reused content policy applies to your channel as a whole … monetization may be removed from your entire channel." 심사자는 "Main theme, Most viewed videos, Newest videos, Biggest proportion of watch time, Video metadata … Channel's 'About' section"을 본다 | 최근 공개 영상은 카드 쇼츠 3편이다(주담대 금리 325회 · 예금 3억 158회 · 금값 14회, series-plan.md 29행). 채널 전체에서 가장 많이 본 영상이 무엇인지는 확인 안 함. 이대로 가면 심사자가 먼저 보는 '최신 영상'이 카드 쇼츠로 채워진다. |
| 5 | **비공개 46편도 정책 대상이다** | 스팸 정책: "This policy applies to all types of content on YouTube, including unlisted and private content". 수익 창출 정책 2025-03-10 공지: "videos undergoing checks (including private videos) may receive an additional review" | 비공개 46편 가운데 45편이 옛 쇼츠다. 2026-09-26 19:06Z~09-28 13:09Z 사이에는 **2시간마다 24시간 내내**(하루 12편) 올라갔다. 같은 제목이 두 번 있다("브로드컴 배당 세후 월 30만원…" 09-24, 09-26). |

### 꼭 바꿔야 할 것

1. **카드 쇼츠 배경음을 편마다 다르게 만든다.** spec의 해시로 코드 진행·템포·음색을 고른다. 올리기 전에 최근 30편의 오디오 해시와 겹치지 않는지 코드로 확인한다(§5 C2).
2. **쇼츠 편수를 줄인다. 채널 전체 하루 1편을 기본으로, 많아도 2편.** 공식 FAQ는 "growth in views across uploads is not correlated with time between uploads"라고 한다. 반대로 공식 도움말에는 "frequently sharing content that doesn't resonate, can, over time, affect your channel's overall performance"라는 문장도 있다. 하루 3편을 뒷받침하는 공식 근거는 없다. shortsdaily.py의 근거는 경쟁 채널 최대치(하루 4.6편)였다.
3. **틀 2종을 5종 이상으로 늘리고, 같은 틀을 연속으로 쓰지 않는다.** 편마다 '그래서 무엇이 다른가'를 한 줄로 해설한다. 정책은 "narrative, commentary, or educational value"를 요구한다.
4. **롱폼에 사람을 넣는다.** 두 가지를 한다.
   - 공개 버튼은 사람이 누른다. 루틴은 '일부 공개(unlisted)'까지만 올린다. 공식 FAQ는 "If I upload a video as unlisted and later flip it public, will that hurt my video performance? No"라고 답한다.
   - 편마다 사장님의 관점 한 단락(왜 이 계산을 했는지, 사장님은 어떻게 보는지)을 넣는다.
   - 가상의 '전문가' 인격은 만들지 않는다. 이름·경력을 붙이지 않고, "제가 추천"이라고 말하지 않는다.
   - 목소리는 사장님 본인 녹음이나 **본인 목소리 복제**를 우선 검토한다. AI 공개 규정은 "Cloning one's own voice to create voice overs or dubs"를 공개 불필요로 명시한다.
5. **롱폼은 주 2편으로 시작한다(4편 아님).** RULES.md의 경쟁 실측(수페TV 주 2.0, 소수몽키 2.9, 싱글파이어 2.1)과 공식 "Quality over quantity"가 같은 방향을 가리킨다.
6. **동네 쇼츠는 목록을 돌며 자동으로 만들지 않는다.** 편마다 사람이 '이 동네만의 질문'을 정한다. 장면 순서·길이는 데이터에서 정해지게 한다. 이전 편과 해설 문장이 겹치는 비율을 코드로 막는다.
7. **`ytupload.py`에 `status.containsSyntheticMedia`를 넣는다.** 사실적인 Veo 장면(실제 장소처럼 보이는 영상)을 쓰면 반드시 `True`다. 공식 예시 "AI generated extra footage of a real place"가 공개 대상이다.
8. **비공개 46편은 공개로 돌리지 않는다.** YPP 신청 전에 삭제할지 사장님이 정한다(§4 R4, 판단 사항).
9. **카페 주소를 매 카드 쇼츠 화면에 넣지 않는다.** 쇼츠 설명란의 링크는 원래 클릭이 안 된다("URLs placed in YouTube Shorts comments and Shorts descriptions are non-clickable"). 대신 채널 프로필 링크와 쇼츠 '관련 동영상' 링크(롱폼으로 연결)를 쓴다.
10. **지금 멈춰 둔 업로드는 §5의 코드 체크 C1~C8을 넣은 뒤 재개한다.**

---

## 1. 공식 정책 원문 [1차]

### 1.1 스팸 정책(Spam Policy)
URL: https://support.google.com/youtube/answer/2801973?hl=en (한국어판 ?hl=ko). 접속 2026-09-30. 예전 이름은 "Spam, deceptive practices & scams policies"다. 지금 제목은 "Spam Policy"이고, 같은 묶음(ref_topic 9282365)에 사칭(2801947)·외부 링크(9054257)·가짜 참여(3399767)·추가 정책(2801981)·재생목록(9713446)이 있다.

- 적용 범위: "This policy applies to all types of content on YouTube, including unlisted and private content, comments, links, posts and thumbnails, and coordinated networks of channels."
  (한국어판: "일부 공개 및 비공개 콘텐츠 … 조직적으로 운영되는 채널 네트워크를 포함한 YouTube에 게시되는 모든 유형의 콘텐츠에 적용됩니다.")
- **Automated or synthetic mass-production**: "Using automated tools or AI to churn out high volumes of similar content with minimal changes. While testing out new creation tools or posting a few variations of a video is ok, we don't allow use of these tools to flood our platform with repetitive content. This includes coordinated mass-production and technical manipulation to bypass filters or trick viewers."
  - 예: "Channels that use the exact same background music and repetitive AI generated imagery across many videos, with each video reading out an AI-generated script."
  - (한국어판 '자동 또는 합성 기반 대량 생산': "자동화 도구나 AI를 사용해 최소한의 수정만 거친 유사 콘텐츠를 대량으로 생성하는 행위입니다 … 예: 여러 동영상에 동일한 배경 음악과 반복적인 AI 생성 이미지를 사용하고, 각 동영상에서 AI가 생성한 스크립트를 그대로 읽는 채널")
- **Engagement manipulation**: "Repetitive or templated content aimed at artificially inflating engagement through bots, coercion, or offering rewards in exchange for likes, views, or subscribers. It's okay to ask viewers to like, comment, or subscribe."
  - 주의: shortsdaily.py 주석과 shorts-research.md 55행이 인용한 "콘텐츠를 반복적으로 또는 템플릿을 사용해 제작하는 행위"는 이 항목의 한국어판 일부다. 온전한 뜻은 "**참여도를 인위적으로 부풀리기 위해**" 템플릿으로 만드는 행위다. 템플릿 자체를 금지하는 문장은 위의 'mass-production' 항목과 수익 창출 정책 쪽에 있다.
- **Off-platform diversion**: "Content created solely to drive users off of YouTube to external sites, especially those hosting prohibited material like malware, adult content, or illegal goods/services."
- **Detection evasion**: "Technical manipulation (such as speeding up audio, heavy filters, cropping) designed to bypass abuse detection."
- **Scams**: "Promoting "get rich quick" investment schemes, fake job offers, or sharing fake "customer support" contact information to steal private data like bank details, passwords, or government IDs."
- **Malicious clickbait**: "Using maliciously misleading titles, thumbnails, descriptions, or imagery to trick users into clicking on a video that does not deliver what was promised." 예: "Uploading a video for which the title offers a full sports match but the video shows only a clip."
- 제재: "If your content violates this policy, we may suspend your monetization or terminate your channel or account." / "For some violations, we may remove the content and issue a warning or a strike against your channel." / "If you get 3 strikes within 90 days, your channel may be terminated."

→ 이 정책의 제재는 **수익 정지나 채널 해지**다. 노출이 조금 줄어드는 수준이 아니다.

### 1.2 채널 수익 창출 정책(YouTube channel monetization policies)
URL: https://support.google.com/youtube/answer/1311392?hl=en. 접속 2026-09-30.

**변경 공지(페이지 맨 위)**
- "July 15, 2025: We're making a minor update to our "repetitious content" policy to better clarify this includes content that is repetitive or mass-produced. We are also renaming this policy from "repetitious content" to "inauthentic content." This type of content has always been ineligible for monetization … There is no change to our reused content policy". 한국어판은 '중복 콘텐츠'를 '**양산형 콘텐츠**'로 바꿨다고 적는다.
- "March 10, 2025: … videos undergoing checks (including private videos) may receive an additional review that may be completed by a human."

**심사하는 것**
- "your content should be original and "authentic." … Be your original creation … Not be mass-produced, generic, repetitive, or manipulative. It should be made for the enjoyment or education of viewers, rather than for the sole purpose of getting views."
- 심사자가 먼저 보는 곳: "Main theme / Most viewed videos / Newest videos / Biggest proportion of watch time / Video metadata (including titles, thumbnails, and descriptions) / Channel's "About" section"

**Generic or Repetitive Content** (2026년 7월 개편된 구성. [2차] Tubefilter 2026-07-13 보도는 "not a new policy … a communications fix"라고 전한다)
- 정의: "content that looks like it's made with a template, or that may feel repetitive to viewers after watching several videos in a row from the same channel."
- 허용: "What's important is that the substance of each video should be materially varied and deliver creative, educational, or other value." 예 "Same intro and outro for your videos, but the bulk of your content is different", "Similar content, like a series … in which each video has a distinct storyline, focus, or concept"
- 불허: "channels where content feels interchangeable from video to video are not allowed to monetize."
  - "Similar or repetitive content with low educational value, commentary, narratives, or minimal variation across videos"
  - "Videos where characters are put in the same situation over and over again with the same outcome (i.e., using a highly similar storyline template across multiple videos)"
  - "Image slideshows, templated storylines, or scrolling text with minimal or no narrative, commentary, or educational value"
  - "AI-generated content made with generic or unoriginal templates giving the impression of mass production without adding the creator's original, authentic insights or perspective"

**Reused content**
- "channels that repurpose content that's already on YouTube or another online source without adding significant original commentary, substantive modifications, or educational or entertainment value."
- "Our reused content policy applies to your channel as a whole. If you have videos that violate our guidelines, or if we cannot clearly tell that you made the content, monetization may be removed from your entire channel."
- 불허 예 중 우리와 가까운 것: "Content that exclusively features readings of other materials you did not originally create, like text from websites or news feeds"
- 허용 예: "Reused content from other online sources where the creator is either visible in the content or explains how the creator added to the content"

**Unsatisfying or Off-putting Content** (2026년 7월 신설 구분)
- "If you use automated tools or templates to help create your content, the final product must still demonstrate your creative vision and provide educational or entertainment value."
- 허용 예: "Content that utilizes creative tools to assist in delivering a unique, well-researched, or creative narrative, like using AI to edit your video scripts or generate a unique background visual for your content"
- 불허 예: "Channels that heavily rely on generic templates or emotionally manipulative themes", "Content that lacks a clear narrative arc or logical progression"

**AI Personas Related to Sensitive Topics** (2026년 7월 신설 구분)
- "This policy refers to channels that use AI-generated personas to deliver information on sensitive topics. This includes any content that presents itself as a human expert providing advice to viewers on topics such as health, legal issues, finances, or politics. … channels uploading this content will not be allowed to monetize."
- 예: "AI-generated podcast hosts offering financial guidance, investment tips, or wealth management advice", "AI personas giving legal advice or interpreting laws"
- 한국어판: "AI 생성 페르소나를 사용하여 민감한 주제에 관한 정보를 제공하는 채널 … 재무 관리 안내, 투자 조언 또는 자산 관리에 대한 조언을 제공하는 AI 생성 팟캐스트 진행자"
- **해석(판단)**: 문구의 중심은 "presents itself as a human expert", 곧 사람 전문가인 척하는 것이다. AI 목소리를 쓴다는 사실만으로 걸린다는 문장은 없다. 다만 '재무' 주제에서 AI 목소리가 계산을 해설하면 심사자가 이 항목으로 볼 여지가 있다. 가르는 기준이 어디인지(얼굴이 없는 TTS 해설이 '페르소나'인지)는 공식 문서에 없다. **확인 안 함.**

**Creator integrity**
- "creators should not encourage organic engagement on non-compliant content before deleting or obfuscating that content."

**적용 대상 형식**
- "when we use the term video on this page, it refers to Shorts, long-form videos, and live streaming."

### 1.3 AI 공개(Disclosing use of GenAI content)
URL: https://support.google.com/youtube/answer/14328491?hl=en. 접속 2026-09-30.

- 공개 대상: "Makes a real person appear to say or do something they didn't do. / Alters footage of a real event or place. / Generates a realistic scene that didn't actually occur."
- 공개 필요 예: "AI generated music", "AI generated extra footage of a real place, like a video of a surfer in Maui for a promotional travel video", "Making it appear as if someone gave advice that they did not actually give"
- 공개 불필요 예: "Production assistance, like using generative AI tools to create or improve a video outline, script, thumbnail, title, or infographic", "Caption creation", "Idea generation", "**Cloning one's own voice to create voice overs or dubs**", "Using an AI-generated or altered animation of a missile in a fully animated video"
- **일반 TTS(남의 목소리가 아닌 합성 목소리) 해설은 필요·불필요 어느 목록에도 이름이 없다.** 위 세 가지 공개 대상 조건 가운데 어느 것에도 해당하지 않으므로 공개 의무는 없다고 읽힌다(해석). 공식 확답은 **확인 안 함.**
- 공개의 불이익: "**Note: Disclosing AI content won't limit a video's audience or impact its eligibility to earn money.**"
- 자동 표시: "YouTube may automatically apply an AI label … for: Content made using YouTube's GenAI tools / Content that contains C2PA metadata / Content that our internal systems detect is Al generated or altered". 제미나이 TTS·Veo 결과물에 SynthID·C2PA가 들어 있어 자동 표시가 붙는지는 **확인 안 함.**
- 미공개 제재: "Creators who consistently choose not to disclose this information may be subject to manual application of a label, or penalties from YouTube, including removal of content or suspension from the YouTube Partner Program."
- API 필드(https://developers.google.com/youtube/v3/docs/videos, 접속 2026-09-30): "status.containsSyntheticMedia … allows the channel owner to disclose that a video contains realistic Altered or Synthetic (A/S) content." **현재 `ytupload.py`의 `upload()`는 이 필드를 보내지 않는다.**
- 우리 배경음(`cardshort.py music()`)은 사인파를 계산해 만든다. 생성형 AI 음악이 아니므로 "AI generated music"에 해당하지 않는다(해석). 나중에 AI 음악 모델로 바꾸면 공개 대상이다.

### 1.4 제목·썸네일·설명·해시태그
- 썸네일 정책(https://support.google.com/youtube/answer/9229980): 금지 목록에 "A thumbnail that misleads viewers to think they're about to view something that's not in the video"
- 성과 FAQ(https://support.google.com/youtube/answer/141805): "Use compelling titles for your videos that accurately represent the content." 피할 것: "Deceiving, misleading, clickbaity or sensational", "Loud: Uses ALL CAPS or !!!!! to overemphasize titles". 뒤에 "These methods can turn potential new viewers away from your content and in some cases may result in your content getting removed for a Community Guidelines violation."라고 덧붙인다.
- 해시태그(https://support.google.com/youtube/answer/6390658): "If a video or playlist has more than 60 hashtags, we'll ignore each hashtag on that content. Over-tagging may result in the removal of your video", "Don't add hashtags that are not directly related to the video", "adding ordinary descriptive tags or repetitive sentences in the description is (still) prohibited"
- 태그: "How important are Tags? Not important. Tags are primarily used to help correct for common spelling mistakes" (141805)

### 1.5 외부 링크
- 외부 링크 정책(https://support.google.com/youtube/answer/9054257): 금지 대상은 가이드 위반 사이트(음란물·멀웨어·피싱·불법 규제 상품 등)로 가는 링크다. 링크의 범위는 넓다. "clickable URLs, showing text of URLs in videos or images, and obfuscated URLs … verbally directing users to other sites". 따라서 **카드 화면의 `cafe.naver.com/firemap` 글자도 '링크'로 취급된다.** 카페가 커뮤니티 가이드를 어기지 않는 한 허용이다. "Affiliate content doesn't violate … Excessively posting affiliate content in dedicated accounts may violate our policies around spam."
- 클릭 가능 여부(https://support.google.com/youtube/answer/13748639): "To reduce spam and scam attempts, URLs placed in YouTube Shorts comments and Shorts descriptions are non-clickable." 클릭되는 곳: 채널 프로필 링크(최대 14개), 롱폼 설명·댓글("you must enable your channel's access to advanced features"), 쇼츠 '관련 동영상' 링크, 최종 화면.
- 쇼츠 관련 동영상(https://support.google.com/youtube/answer/14075157): "A related video allows you to showcase your Videos, Shorts, and Live in the Shorts player … Viewers will see a clickable link below your channel handle." 고급 기능이 있어야 쓸 수 있다.
- 최종 화면(https://support.google.com/youtube/answer/6388789): 외부 사이트 링크 요소는 "If you're in the YouTube Partner Program"일 때만 쓸 수 있다.

### 1.6 경고·스트라이크·해지
- 스트라이크 기본(https://support.google.com/youtube/answer/2802032): "the first violation is typically only a warning … you can take an optional policy training". 첫 스트라이크는 1주 업로드 금지, 두 번째는 2주 금지다. "3 strikes in the same 90-day period may result in your channel being permanently removed". "Sometimes a single case of severe abuse will result in channel termination without warning." "**Deleting your content doesn't remove a strike. We may also issue a Community Guidelines strike on deleted content.**"
- 해지(https://support.google.com/youtube/answer/2802168): 해지 사유는 "Repeated violations …", "A single case of severe abuse (such as predatory behavior, **spam**, or pornography)", "Dedication to a policy violation"이다. 해지되면 "you are prohibited from using, possessing, or creating any other YouTube channels". 이의 신청은 1년 안에 두 번까지 할 수 있다.
- 우회 금지(2801981): "Posting content previously removed … or content from creators who have been terminated is considered circumvention".

→ **스팸은 '단 한 번으로도 해지' 사유 목록에 이름이 올라 있다.** 대량 자동 생성이 스팸으로 판정되면 스트라이크 세 번을 거치지 않고 바로 해지될 수 있다.

### 1.7 금융과 관련된 규정
- 스팸 정책의 Scams: "get rich quick" 투자 스킴 홍보 금지(1.1).
- 수익 창출 정책의 AI 페르소나: 재무 조언을 하는 AI 인격은 수익 창출 불가(1.2).
- 추천에서 품질을 우선하는 주제(https://www.youtube.com/intl/en_us/howyoutubeworks/product-features/recommendations/, 영어 문장은 WebFetch 도구로 뽑았고 같은 뜻의 한국어판은 curl로 직접 확인): "For topics where accuracy and high-quality are key — like news, **personal finance**, and medical and scientific information". 한국어판: "뉴스, 개인 금융, 의료 및 과학 정보와 같이 정확성과 높은 품질이 요구되는 주제의 경우 YouTube는 다양한 도구를 사용하여 고품질 콘텐츠를 우선적으로 표시합니다."
- 같은 페이지: "we also consider the reputation and the quality of a channel to determine how, when, and to whom the content can be surfaced to", "use external evaluators to help us understand how an average viewer might perceive the content"
- 검색(https://support.google.com/youtube/answer/16090438, howyoutubeworks 검색 주소가 여기로 넘어간다): "for quality, our system is designed to identify signals that can help determine which channels demonstrate expertise, authoritativeness, and trustworthiness on a given topic."
- 사칭(https://support.google.com/youtube/answer/2801947): 금지 예 "Using AI to make it look like a famous person is willfully participating in your video or endorsing a product", "Misrepresenting an individual by using an AI version of their voice". → '대가 발언'(버핏 등)을 AI 목소리로 연기시키면 안 된다. 글자로 인용하고 출처를 단다.
- 유해·위험 콘텐츠(2801964): 금융과 관련된 항목은 "Cryptophishing" 하나다(grep으로 확인).
- 규제 상품(9229611): 금융 쪽은 "Bank account passwords, stolen credit cards, or other financial information", 무인증 도박, "Promising the viewer guaranteed returns via online gambling" 정도다. 우리와 무관하다.
- 광고주 친화 가이드(https://support.google.com/youtube/answer/6162278): 본문을 "financ"로 검색했지만 금융 전용 항목은 없었다.

### 1.8 YPP 자격과 2027년 변경
- 자격(https://support.google.com/youtube/answer/72851): "1,000 subscribers with 4,000 qualified watch hours in the last 12 months, or … 1,000 subscribers with 10 million qualified Shorts views in the last 90 days." "any qualified watch hours from Shorts views in the Shorts Feed won't count towards the 4,000". 비공개·일부 공개·삭제된 영상의 시청 시간은 인정되지 않는다.
- 심사: "Our automated systems and human reviewers will review your channel as a whole". 신청 후에는 "Changes to your video privacy settings or deletion of video might impact the status of your application."
- "Starting February 1, 2027, we are introducing updates to the YouTube Partner Program (YPP)."
- 쇼츠 수익(https://support.google.com/youtube/answer/12504220): "Starting February 1, 2027, to be eligible to earn a share of Shorts ad revenue from the Creator Pool … you will need to have at least 10 million qualified Shorts views in the last 90 days."
- **2027-02-01 새 가입 문턱(확인 2026-12-07, answer/12843009·blog.youtube 2026-08-10)**: 광고 수익 나눔(Watch Page 모듈)은 새 채널에 "8,000 qualified watch hours in the last 365 days, or 20M qualified Shorts views in the last 90 days" + 구독 1,000(도움말 쪽만 적음, 블로그엔 빠짐). 지금 들어가 있는 채널은 영향 없음. 팬 후원 등급(구독 500 + 3,000시간 또는 쇼츠 3M)은 그대로. 활동 유지: 365일 1,000시간 또는 90일 쇼츠 100만 또는 90일마다 롱폼 2편·쇼츠 5편. 약관 수락 기한 2027-01-31(가입한 채널만 해당).
- → 우리는 2/1 전 1,000명·4,000시간을 못 채우니(12/7 구독 69·롱폼 286시간) **광고 수익 목표선은 사실상 8,000시간**이 된다. 롱폼 시청 시간이 유일한 손잡이 — 쇼츠 20M은 지금 90일 6만의 330배.
- → 우리 규모(구독 39)에서 쇼츠 자체의 수익은 2027년 이후 사실상 없다. 쇼츠의 역할은 **롱폼과 카페로 사람을 보내는 통로**다. 반대로 쇼츠 품질이 채널 전체의 수익화 심사를 망칠 수 있다(1.2 "channel as a whole").

---

## 2. 추천 시스템 — 유튜브가 직접 한 말

| 질문 | 공식 답(원문) | 출처 |
|---|---|---|
| 무엇을 보고 추천하나 | "What they watch / What they don't watch / What they search for / Likes and dislikes / 'Not interested' feedback" | [1차] 141805 성과 FAQ |
| 목표 | "Help each viewer find videos they want to watch / Maximize long-term viewer satisfaction" | [1차] https://support.google.com/youtube/answer/16533387 |
| 채널이 밀어 주나, 시청자가 찾나 | "Our recommendation system doesn't promote videos to your audience but rather finds videos for your audience when they visit YouTube … not all videos are eligible to be recommended." | [1차] 141805 |
| 신호 종류 | "clicks, watchtime, survey responses, sharing, likes, and dislikes". 만족도 설문: "Only videos that you rate highly with four or five stars are counted as valued watchtime." 설문을 안 한 사람의 답은 모델로 예측한다. | [1차] 블로그 "On YouTube's recommendation system"(Cristos Goodrow, 2021-09-15) https://blog.youtube/inside-youtube/on-youtubes-recommendation-system/ |
| 개인화 신호 | "what videos they choose to watch, ignore, or dismiss ('not interested' feedback), how long and how much of a video they watch … likes, shares, comments, 'not interested' feedback, and survey responses … channels a user subscribes to and the languages of content they consume." | [1차] 16533387 |
| 홈 | "Performance -- How well your video has interested and satisfied similar viewers … Watch and search history -- How often your audience watches a channel or topic and how many times we've already shown each video." | [1차] 141805 |
| 추천(다음 동영상) | "ranked to offer your audience videos they're most likely to watch next … often related to the video your audience is watching, but they can also be personalized" | [1차] 141805 |
| 검색 | "Relevance, Engagement, Quality … how well the title, tags, description, and video content match … the watch time of a particular video for a particular query … expertise, authoritativeness, and trustworthiness" | [1차] 16090438 |
| 채널 평판 | "consider the reputation and the quality of a channel to determine how, when, and to whom the content can be surfaced" | [1차] howyoutubeworks 추천 페이지 |
| 영상 단위인가 채널 단위인가 | "Our systems rely more on video and audience-level signals … What can lead to a decline in overall channel views is when viewers stop watching most of your videos when they're recommended to them." 그리고 "**frequently sharing content that doesn't resonate, can, over time, affect your channel's overall performance.**" | [1차] 141805, 16533387 |
| 벌칙 상자가 있나 | Todd Beaupré: "We aim to not overemphasize historical data if that data isn't particularly predictive of future video performance", "For the most part, the algorithm for Discovery is focused more on individual videos." | [1차·간접] SEJ 2024-03-04 https://www.searchenginejournal.com/youtube-algorithm-myths-debunked-insights-from-the-growth-team/510091/ |
| 업로드 빈도 | "Do I need to upload daily or at least once a week? No … growth in views across uploads is not correlated with time between uploads." 반면 추천 트래픽이 줄어드는 흔한 이유로 "Uploading less frequently than usual."을 든다. | [1차] 141805 |
| 양과 질 | "Quality over quantity: Prioritize consistent quality content over a high frequency of uploads." "the algorithm doesn't penalize creators for" taking breaks | [1차] 16533387 |
| 쉬면 손해인가 | "We studied thousands of channels that took a break and found no correlation between break length and changes in views." | [1차] 141805 |
| 게시 시각 | "Publish time is not known to impact a video's long-term performance." | [1차] 141805, 16533387 |
| 제목·썸네일 바꾸기 | "Maybe, but it's because our systems are responding to how viewers are interacting with your video differently … don't change what's working." | [1차] 141805 |
| 일부 공개 → 공개 | "If I upload a video as unlisted and later flip it public, will that hurt my video performance? No, what matters is how viewers respond after it's been published." | [1차] 141805 |
| 수익화 여부가 노출에 영향? | "No, our search and recommendation system doesn't know which videos are monetizing and which are not." | [1차] 141805 |
| 좋아요·싫어요 | "Somewhat. Likes and dislikes are some of the hundreds of signals" | [1차] 141805 |
| 시청 비율 vs 시간 | "relative watch time is more important for short videos and absolute watch time is more important for longer videos." | [1차] 141805 |
| 영상 삭제 | Todd Beaupré(당시 홈·추천 제품 책임자) X 게시물: "YouTubers: Don't delete videos unless you have a very, very good reason. When you delete a video, you delete your channel's connection to the audience that watched that video. If you want to maximize your growth, keep your videos public or unlist them if you must." Rene Ritchie가 리트윗했다. | [1차·간접] SEJ 2024-03-25 https://www.searchenginejournal.com/youtube-warns-channels-against-deleting-videos/512126/ (원 게시물 X는 직접 열지 않음) |
| 비공개 영상이 추천에 주는 영향 | 공식 설명 없음. 정책은 비공개에도 적용된다(1.1, 1.2). | **확인 안 함** |
| 새 채널 초기 노출 | 공식 문서에는 "Videos watched by similar viewers and new videos are also shown"(141805), "YouTube aims to give as many videos as possible a chance to be discovered"(16533387) 정도만 있다. '새 채널 부스트'를 인정하거나 부정하는 문장은 없다. | **확인 안 함** |
| 채널 단위 차단 | 시청자는 "Don't recommend channel"을 고를 수 있고 "Your 'Not Interested' and 'Don't recommend channel' feedback may be used to tune your recommendations." → 반복적인 쇼츠에 이 버튼이 눌리면 그 시청자에게는 **롱폼까지 채널 전체가** 빠질 수 있다(마지막 부분은 해석). | [1차] https://support.google.com/youtube/answer/6342839 |
| 쇼츠 지표 | "How many chose to view — Highlights the percentage of times that viewers viewed your Shorts versus swiped away." | [1차] https://support.google.com/youtube/answer/12942217 |
| 쇼츠 썸네일 | Jenny Hoyos(크리에이터, 유튜브 쇼츠 제품 책임자 Todd Sherman과 대담): "Thumbnails are not important because 99.9% of the views are coming from the Shorts feed…As far as channel marketing and branding, I think thumbnails are very important." | [1차 블로그의 크리에이터 발언] https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/ (2025-01-28) |
| 쇼츠 → 롱폼 | Todd Beaupré X 게시물(2022): "Recommendations now consider recent long-form videos from channels the viewer watches in Shorts." 그리고 "Same audience? Same channel. Different audience? Different channel." | [1차·간접] vidIQ 2022-08-22 https://vidiq.com/blog/post/youtube-recommends-long-form-videos-shorts-viewers/ (X 원문은 직접 열지 않음) |
| 쇼츠가 롱폼을 깎아 먹나 / '형식별 추천 분리'(2025~26) | 검색 요약에 "fully separated", "format-aware discovery" 같은 말이 나왔지만 유튜브 원문은 찾지 못했다. | **확인 안 함** |
| 알고리즘 조언의 요지 | Rene Ritchie: "The algorithm follows the audience, so please the audience." 공식 도움말: "Instead of asking, 'Does the algorithm like my content?,' creators should focus on their 'audience'" | [1차·간접] Tubefilter 2024-08-26, [1차] 16533387 |
| 품질 낮은 AI 콘텐츠 | Neal Mohan 2026 서한: "To reduce the spread of low quality AI content, we're actively building on our established systems that have been very successful in combatting spam and clickbait, and reducing the spread of low quality, repetitive content." "AI will remain a tool for expression, not a replacement." | [1차] https://blog.youtube/inside-youtube/the-future-of-youtube-2026/ (2026-01-21) |
| 조회수 집계 변경 | "Starting August 24, 2026, for all video formats (long-form, Live, and Shorts) on a channel, viewCount will be updated to count views the moment a video begins to play" → 9월 말 조회수는 8월 이전 숫자와 바로 비교할 수 없다. | [1차] Data API videos 문서 |

**뜻하는 것**
1. 추천은 '시청자가 만족했는가'로 돈다. 업로드를 많이 한다고 늘지 않는다.
2. 대부분은 영상 단위로 판단되지만 두 가지는 채널 단위다. 하나는 "반응 없는 영상을 자주 올리면 채널 전체 성과에 영향", 다른 하나는 시청자의 '채널 추천 안 함'이다.
3. 개인 금융은 유튜브가 명시적으로 '정확성·품질 우선' 주제로 분류해 둔 분야다. 출처 표기와 정확성은 규정 준수이면서 곧 노출 요인이다.

---

## 3. 2차 자료 — 실제 단속 사례와 살아남은 쪽의 차이 [2차]

| 날짜 | 사건 | 출처 |
|---|---|---|
| 2025-07 | "inauthentic content" 개명 직전 TeamYouTube X: "this is a minor update … to help us *better identify* when content is mass-produced or repetitive. This type of content has already been ineligible for monetization for years". Rene Ritchie 영상: 반응·클립 채널을 겨냥한 변경이 아니라고 했다. 커뮤니티 공지가 든 '대량 생산' 예: 표면만 다른 해설 이야기, 같은 해설이 붙은 슬라이드쇼 | Yahoo Tech 2025-07-10(TeamYouTube 게시물 인용), TechCrunch 2025-07-09, SEJ https://www.searchenginejournal.com/youtube-clarifies-monetization-update-targeting-spam-not-reaction-channels/550755/, PPC Land(커뮤니티 공지 인용). 커뮤니티 공지 원문은 열지 못함(**확인 안 함**) |
| 2025-12 | 가짜 AI 영화 예고편 채널 Screen Culture·KH Studio(합계 구독 200만+, 조회 10억+) 해지. 먼저 광고가 정지됐다가, 제목에 "fan trailer", "parody", "concept trailer"를 붙이자 수익화가 복구됐다. 그 표시를 다시 떼자 해지됐다. "YouTube's position is that the channels' decision to revert to their previous behavior violated its spam and misleading-metadata policies." | Deadline https://deadline.com/2025/12/youtube-terminates-screen-culture-kh-studio-fake-ai-trailer-1236652506/ |
| 2026-01 | Kapwing 'AI 슬롭 상위 100채널' 가운데 16곳 삭제 또는 영상 전부 삭제(구독 3,500만, 누적 조회 47억, 연 수익 약 1,000만 달러). 1위 CuentosFacianantes(드래곤볼 AI 이야기), Imperiodejesus, Super Cat League | XDA 2026-01-29 https://www.xda-developers.com/youtube-just-deleted-over-4-7-billion-views-worth-ofai-slop-videos/ |
| 2026-03 | 모바일에 'AI 슬롭처럼 느껴지는가' 5점 설문 팝업이 등장했다는 보도 | The Next Web 2026-06-15 https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage (유튜브 공식 확인 **안 함**) |
| 2026-06 | 얼굴 없는 채널이 AI를 쓰지 않았는데도 불이익을 받는다는 보도. The Hollywood Reporter가 인용한 Doctor NOS(구독 170만): "the people who do the same content as me without their face in it, most of them are getting demonetised." '좁은 교육 주제'가 넓은 주제보다 잘 버텼다는 관찰도 있다. "algorithm now favours on-camera hosts"라는 주장이 나오지만 유튜브가 인정한 사실은 아니다 | TNW 2026-06-15(THR 재인용). 얼굴 선호 주장은 **확인 안 함** |
| 2026-07 | 수익 창출 정책을 3구분(Generic/Unsatisfying/AI Personas)으로 재구성 — "not a new policy … a communications fix" | Tubefilter 2026-07-13 https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/ |
| 2026-07 | 구글 연구진 논문 "Scalable Detection of Adversarial Synthetic Slop and Coordinated Media Abuse"(S-CTS): 6개월 동안 5만 개 클러스터, 13만 채널을 해지했다고 보고. 분류기가 쓰는 신호에 "templated, scripted narratives and **non-human publishing frequency**"가 들어 있다. 같은 템플릿을 공유하는 계정 묶음을 통째로 해지한다. 기사 스스로 "treat this as published research rather than a confirmed description of live YouTube infrastructure"라고 적는다 | Fstoppers 2026-07-19 https://fstoppers.com/artificial-intelligence/how-google-machine-terminated-130000-ai-slop-youtube-channels-six-months-903645 (논문 원문은 열지 않음 — **확인 안 함**) |

**살아남은 쪽과 무엇이 달랐나** — 근거가 있는 것만 적는다.
- Screen Culture 사례: 같은 영상이라도 **메타데이터가 정직하면(“fan trailer” 등) 수익화가 복구**됐고, 그 표시를 떼자 해지됐다. 원인은 AI를 썼다는 사실이 아니었다. 기만적 메타데이터와 반복 생산이 원인이었다(Deadline).
- 삭제된 채널의 공통점: 편끼리 거의 같은 이야기 구조("episodes differed only in character names and plot fragments")와 하루 여러 편 게시. 이 묘사는 OutlierKit(2026-03-03, 업체 블로그)에 나온다. 신뢰도가 낮아 참고로만 둔다.
- '좁은 교육 주제 + 사람의 편집 판단'이 버틴다는 말은 여러 보도에 되풀이된다. 하지만 통계로 입증한 자료는 찾지 못했다. **확인 안 함.**
- 얼굴이 나오면 안전하다는 공식 근거는 없다. 수익 창출 정책의 허용 예에 "Content that primarily features the uploading creator in the video"(재사용 콘텐츠 항목)가 있을 뿐이다.

---

## 4. 파이프라인 위험 지도

| # | 위험도 | 정책 원문(요지) | 지금 우리가 하는 것 | 바꿔야 할 것 |
|---|---|---|---|---|
| R1 | **높음** | 스팸 "exact same background music … across many videos"; 수익 "looks like it's made with a template", "feel repetitive … after watching several videos in a row" | 카드 쇼츠 배경음이 매편 같은 파일(`music()`에 난수가 없고 코드 진행이 고정). 틀 2종. 목소리 없음. 6~7초. 하루 3편·3.5시간 간격(`DAY_CAP, MIN_GAP_H = 3, 3.5`) | ① 음악 파라미터(코드 진행 8종 이상·템포·음색·조)를 spec 해시로 고르고, 최근 30편과 오디오 해시가 같으면 막는다. ② 레이아웃을 5종 이상으로 늘리고 같은 레이아웃 연속 금지. ③ `DAY_CAP` 1(최대 2)로. ④ 편마다 '그래서' 한 줄 해설을 필수 필드로(`takeaway`) 만든다. ⑤ 최근 30편 제목과 비슷하면 막는다(§5) |
| R2 | **높음** | 수익 "AI Personas … presents itself as a human expert providing advice … finances"; 스팸 예 "each video reading out an AI-generated script"; 수익 "without adding the creator's original, authentic insights or perspective" | 롱폼: 제미나이 TTS 해설, 대본은 Claude·제미나이 초안, 자동 루틴 제작, 사람은 화면에 없음, 주 4편 계획 | ① 루틴은 **일부 공개**까지만 올리고, 공개 전환은 사람이 한다(141805: 일부 공개 → 공개는 불이익 없음). ② 편마다 사장님 관점 한 단락. ③ 가상 인격(이름·경력·"제가 추천") 금지를 대본 검사에 넣는다. ④ 사장님 녹음이나 본인 목소리 복제를 검토한다(공개 불필요 명시 항목). ⑤ 첫 장면·설명란에 "투자 권유가 아닌 계산 설명" 표기. ⑥ 주 2편으로 시작 |
| R3 | **높음** | 수익 "templated storylines", "same situation over and over again with the same outcome"; 스팸 "high volumes of similar content with minimal changes" | 동네 쇼츠: tour.py가 동 이름만으로 전부 만든다. 첫 문장·장면 길이·목소리가 고정. 60~90초 세로(3분 이하이므로 쇼츠로 분류된다, 15424877) | ① 동네 목록을 도는 자동 실행 금지, 편마다 사람이 '질문' 한 줄을 정한다. ② 장면 순서와 길이는 데이터(단지 수·거래 수·이상치)에서 나오게. ③ 이전 편과 해설 문장 겹침 20% 이하(인트로·아웃트로 제외). ④ 주 2편 상한을 코드로. ⑤ 오픈스트리트맵 출처 표기 유지(ODbL) |
| R4 | 중간 | 스팸·가이드는 비공개에도 적용된다. 수익 심사는 비공개 영상도 볼 수 있다. 가이드 스트라이크는 "deleted content"에도 줄 수 있다 | 비공개 46편(쇼츠 45 + 롱폼 1). 2시간마다 24시간 내내 업로드한 기록, 같은 제목 중복 1쌍. BACKLOG Y10에 "비공개 유지, 삭제도 안 함"으로 정해져 있다 | ① 공개 전환 금지(이미 결정). ② **판단 사항**: 비공개였으니 이 영상을 본 시청자가 없고, Beaupré가 말한 '시청자와의 연결'은 끊길 게 없다(해석). 반면 삭제해도 이미 난 스트라이크는 사라지지 않는다(지금 스트라이크는 없음). YPP 신청 전에 삭제할지 사장님이 결정하도록 올린다. ③ 루틴이 쇼츠를 `private`로 쌓아 두는 단계는 이미 멈췄다 — 다시 켜지 않는다 |
| R5 | 중간 | AI 공개: "AI generated extra footage of a real place"는 공개 필수. 계속 공개하지 않으면 라벨 강제·삭제·YPP 정지 | `ytupload.py`에 `containsSyntheticMedia` 없음. RULES.md에는 분위기 장면을 Veo로 만든다고 되어 있다 | `upload()`에 `synthetic` 인자를 넣는다. 제작 목록(manifest)에 Veo나 사실적 생성 이미지가 있으면 `True`를 강제. 실존 인물의 목소리·얼굴 합성은 업로드를 막는다 |
| R6 | 중간 | 스팸 "Content created solely to drive users off of YouTube"; 해시태그 도움말 "repetitive sentences in the description is (still) prohibited"; 쇼츠 설명 링크는 클릭 불가 | 카드 화면 하단에 매편 `cafe.naver.com/firemap`. 설명란 끝에 같은 두 줄 고정("금리·예금·연금·부동산 숫자를 매일 정리하는 곳 — 파이어맵 카페" + 주소) | ① 카드 화면의 카페 주소를 뺀다(쇼츠는 영상 안에서 완결되게). ② 채널 프로필 링크에 카페를 둔다. ③ 쇼츠 '관련 동영상'으로 롱폼을 연결한다. ④ 롱폼 설명란의 카페 링크는 그 편의 전체 표 글 1개(RULES.md 5장 유지). 한 줄짜리 고정 문구 자체는 위험이 낮다(해석) |
| R7 | 중간 | 성과 FAQ "accurately represent the content", "ALL CAPS or !!!!!"; 스팸 Malicious clickbait | 제목이 질문 + 숫자. 숫자는 사실표 대조(`check()`)를 거친다 | 코드로: 느낌표 2개 이상, 영어 대문자 단어, 과장 단어를 막는다. 판단으로: 제목이 묻는 것에 영상이 처음 30초(쇼츠는 첫 카드) 안에 답하는가 |
| R8 | 중간 | 추천 "personal finance" 품질 우선; 사칭 "AI version of their voice"; AI 공개 "Making it appear as if someone gave advice that they did not actually give" | 개별 종목(엔비디아 등), 매수·매도 표현 없음. 롱폼 기획에 '대가 발언' 장면 유형이 있다 | 인물 발언은 글자로 인용하고 출처·날짜를 단다. AI 목소리로 연기시키지 않는다. 가격 예측·목표가를 쓰지 않는다. 설명란에 출처 목록을 필수로 |
| R9 | 낮음~중간 | [2차] S-CTS 논문 신호 "non-human publishing frequency"(실제 적용 여부는 확인 안 함) | 예전 루틴은 2시간 간격으로 하루 12편, 밤낮없이 올렸다 | 편수를 줄이는 게 본질이다. **탐지를 피하려고 시각을 무작위로 흩뜨리는 건 금지** — 스팸 정책의 "technical manipulation to bypass filters"에 해당한다. 사람이 승인한 시각에 공개한다 |
| R10 | 낮음 | 해시태그 60개 초과 무시, 무관한 해시태그 금지 | 3~5개(`check()`가 막는다) | 유지 |
| R11 | 낮음 | 3분 이하 쇼츠는 1분이 넘고 Content ID가 걸리면 차단 | 음악은 직접 합성(Content ID 없음) | 유지. 오디오 라이브러리 곡으로 바꾸면 라이선스 조건을 확인한다 |
| R12 | 낮음 | 삭제에 대한 Beaupré 조언 | 공개 영상을 지운 적 없음(확인한 범위) | 공개된 영상 중 조회가 있는 것은 지우지 말고, 필요하면 일부 공개로 돌린다 |
| R13 | 정보 | 2027-02-01부터 쇼츠 수익은 90일 1,000만 회 이상일 때만 | 쇼츠를 하루 3편 | 쇼츠 목표를 '수익'이 아니라 '롱폼·카페 유입'으로 잡고 지표도 그렇게 잰다(관련 동영상 클릭, 구독 전환) |

---

## 5. 업로드 전 체크리스트

### 5.1 코드로 막을 수 있는 것 (shortsdaily.py `check()`/`gate()`와 롱폼 업로드 관문에 넣을 것)

| ID | 검사 | 막는 조건 | 근거 |
|---|---|---|---|
| C1 | 편수 상한 | 채널 전체 공개 쇼츠 하루 1편(환경 변수로 2편까지). 롱폼 주 2편. 동네 쇼츠 주 2편. 기존 `channel_today()`처럼 유튜브 API로 직접 센다 | 1.1 mass-production, 2장 빈도 무관·"doesn't resonate" |
| C2 | 배경음 중복 | 이번 wav의 sha256(또는 음악 파라미터 튜플)이 최근 30편 로그에 있으면 막는다 → `log.jsonl`에 `audio_hash` 필드 추가 | 1.1 예시 "exact same background music" |
| C3 | 틀 반복 | 직전 편과 레이아웃이 같으면 막는다. 최근 10편 중 한 레이아웃이 50%를 넘으면 막는다 | 1.2 "looks like it's made with a template" |
| C4 | 제목·주제 중복 | 최근 30편 제목과 글자 3-gram 자카드 유사도 0.6 이상이면 막는다. 사실표 재사용 금지는 이미 있다(`facts` 중복). 같은 종목·같은 지표를 14일 안에 반복하면 막는다 | 비공개 46편에 같은 제목 중복 실례 |
| C5 | 해설 중복(롱폼·동네) | 대본 문장 중 이전 편들과 똑같은 문장이 20%를 넘으면 막는다(인트로·아웃트로 각 1문장은 뺀다) | 1.2 "Same intro and outro … but the bulk of your content is different" |
| C6 | 숫자 대조 | 이미 있음(`check()` 사실표 대조). 롱폼 대본에도 같은 함수 적용 | 추천 "personal finance" 품질 우선 |
| C7 | 금지 표현 | 기존 목록(사세요·사지 마·무조건…)에 더해 "추천 종목", "수익 보장", "원금 보장"(예금자보호 설명은 예외 목록), "!!", 영어 전부 대문자 단어, 1인칭 전문가 사칭("전문가인 제가", "제가 추천") | 141805 "Loud", 1.2 AI Personas, 1.1 Scams |
| C8 | AI 공개 | 제작 목록에 Veo·사실적 생성 이미지가 있으면 `containsSyntheticMedia=True`가 아닌 한 업로드를 막는다. 실존 인물 음성·얼굴 합성 플래그가 있으면 무조건 막는다 | 1.3 |
| C9 | 설명란 형식 | 출처 줄 필수. 카페 링크 1개 이하. 해시태그 3~5개. 롱폼은 챕터 00:00 시작, 3개 이상, 각 10초 이상. 설명 본문이 직전 편과 80% 넘게 같으면 막는다 | 9884579 챕터 규칙, 6390658 |
| C10 | 사람 승인 | 롱폼·동네 쇼츠는 `approved.json`(승인자·시각·영상 해시)이 없으면 `public`으로 올리지 못한다. 루틴은 `unlisted`까지만 | 1.2 "final product must still demonstrate your creative vision", 141805 일부 공개 → 공개 무해 |
| C11 | 비공개 쌓기 금지 | 업로드 privacy가 `private`면 막는다(테스트는 로컬 렌더로) | R4 |
| C12 | 길이·형식 | 쇼츠는 180초 이하 세로. 60초를 넘으면 외부 음원 금지. 카드 글이 안전 영역을 넘으면 막는다(지금은 경고만 찍는다 → 막는 쪽으로) | 15424877 |
| C13 | 화면 URL | 카드 쇼츠 프레임에 외부 주소 문자열이 있으면 막는다(`foot` 기본값 변경) | R6 |

### 5.2 판단만 할 수 있는 것 (승인자가 매번 답하는 5문항)

1. **바꿔 끼우기 시험**: 이 편의 제목·숫자만 바꿔 다른 편이 되는가? 그렇다면 올리지 않는다(정책 "interchangeable from video to video").
2. **연달아 보기 시험**: 채널 최근 5편을 연달아 봤을 때 반복적이라고 느끼는가(정책 "after watching several videos in a row")?
3. **약속 이행**: 제목이 묻는 것에 첫 30초(쇼츠는 첫 화면) 안에 답하는가? 썸네일 숫자가 영상에 그대로 나오는가?
4. **조언으로 들리는가**: 시청자가 "이걸 사라는 거구나"로 받아들일 문장이 있는가? AI 목소리가 사람 전문가인 척하는가?
5. **사람의 몫**: 이 편에 사장님(또는 파이어맵)만의 관점·판단이 한 곳이라도 들어갔는가? 카페가 없어도 영상만으로 완결되는가?

---

## 6. 허용되고 근거 있는 최적화

| 항목 | 할 것 | 근거(원문) |
|---|---|---|
| 제목 | 내용을 정확히 대표하는 질문 + 숫자. 검색어를 앞쪽에 둔다. 느낌표·대문자 강조는 쓰지 않는다 | "Use compelling titles for your videos that accurately represent the content" (141805). 검색 관련성 "how well the title, tags, description, and video content match" (16090438) |
| 제목·썸네일 스타일 | 편마다 내용은 다르게, **겉모양 스타일은 일관되게**(파이어맵 색·배치) | "a consistent title and thumbnail style makes your videos instantly identifiable" (16533387) — 겉모양이 일관된 것과 내용이 같은 템플릿인 것은 다르다(1.2 "Same intro and outro … but the bulk of your content is different") |
| A/B 테스트 | 롱폼에 제목·썸네일을 최대 3개까지 시험한다. 오래된 영상부터 | "Creators can test and compare up to 3 different titles and thumbnails … highest watch time will be shown to all viewers", "You are not able to A/B test Shorts", "we recommend testing older videos first" (13861714) |
| 처음 30초 | 제목이 약속한 답을 30초 안에 보여 준다 | "Intro tells you what percentage of your audience still watched your video after the first 30 seconds … The content in the first 30 seconds matched the viewer's expectation of the video's thumbnail and title." (9314415) |
| 볼거리 배치 | 가장 강한 장면을 앞쪽으로 | "If the top moments are occurring in a later portion in the video, consider introducing the compelling content earlier" (9314415) |
| 시청 지속 | 쇼츠는 비율, 롱폼은 절대 시간 | "relative watch time is more important for short videos and absolute watch time is more important for longer videos" (141805) |
| 만족도 | 조회 수보다 '보고 나서 만족했는가'. 낚시 없이 약속을 지킨다 | valued watchtime(블로그 2021), "Maximize long-term viewer satisfaction" (16533387) |
| 챕터 | 롱폼 설명란에 00:00부터 3개 이상, 각 10초 이상 | 9884579 |
| 최종 화면 | 마지막 5~20초에 다음 편·재생목록·구독(외부 링크 요소는 YPP 이후) | 6388789 |
| 시리즈·재생목록 | 시리즈 A~D를 재생목록으로. "이게 좋았다면 다음은…" 안내 | "develop content series to encourage continued viewing, and use clear calls to action … playlists, and end screens" (16533387) |
| 게시 빈도 | 꾸준하되 적게. 쉬어도 된다. 평소보다 갑자기 줄이지는 않는다 | "not correlated with time between uploads", "Quality over quantity", 추천 감소 사유 "Uploading less frequently than usual" (141805, 16533387) |
| 게시 시각 | 신경 쓰지 않아도 된다(사람 승인 시각에 공개) | "Publish time is not known to impact a video's long-term performance" (141805) |
| 쇼츠 → 롱폼 | 쇼츠마다 관련 롱폼을 '관련 동영상'으로 연결한다. 같은 청중이면 같은 채널 | 14075157. Beaupré "Recommendations now consider recent long-form videos from channels the viewer watches in Shorts", "Same audience? Same channel." (vidIQ 2022 인용, [1차·간접]) |
| 쇼츠 첫 화면 | 스와이프되지 않게 첫 화면에서 질문과 답의 실마리를 준다. 쇼츠 썸네일보다 첫 프레임이 중요하다 | "How many chose to view … viewed your Shorts versus swiped away" (12942217). 쇼츠 썸네일 발언(블로그 2025-01-28) |
| 검색 품질 | 출처·기준일을 화면과 설명에 항상 넣는다. 한 주제에서 전문성이 쌓이게 시리즈를 이어 간다 | "which channels demonstrate expertise, authoritativeness, and trustworthiness on a given topic" (16090438). 개인 금융 품질 우선(howyoutubeworks) |
| 태그 | 신경 쓰지 않는다(오타 보정용) | "Tags … Not important" (141805) |
| 삭제 | 조회가 있는 공개 영상은 지우지 말고, 필요하면 일부 공개로 돌린다 | Beaupré(SEJ 2024-03-25) |
| 실험 | 새 형식 시도는 괜찮다. 다만 반응 없는 것을 계속 반복하지는 않는다 | "a single experiment that doesn't land won't necessarily hinder your channel's potential … frequently sharing content that doesn't resonate, can, over time, affect your channel's overall performance" (16533387) |
| AI 공개 표시 | 해당하면 켠다. 켜도 손해가 없다고 공식 명시 | "Disclosing AI content won't limit a video's audience or impact its eligibility to earn money." (14328491) |

---

## 7. 확인 안 함 목록
- 일반 TTS(남의 목소리가 아닌 합성 음성) 해설이 AI 공개 대상인지에 대한 유튜브의 명시적 답. 조건 문구상 대상이 아니라고 읽힌다는 것은 해석이다.
- 얼굴 없는 TTS 해설이 "AI Personas"의 '페르소나'에 해당하는지를 가르는 기준.
- 2025-07 TeamYouTube 커뮤니티 공지 원문(도움말 커뮤니티 페이지가 스크립트로 그려져 가져오지 못함. SEJ·PPC Land 인용만 확인).
- Todd Beaupré·TeamYouTube의 X 게시물 원문(언론 인용으로만 확인).
- 쇼츠와 롱폼 추천이 2025~26년에 '완전히 분리'됐다는 주장.
- 알고리즘이 얼굴 나오는 영상을 우대한다는 주장(TNW).
- S-CTS 논문 원문, 그리고 그 시스템이 실제로 유튜브에서 돌아가는지.
- 제미나이 TTS·Veo 출력에 SynthID·C2PA가 붙어 유튜브가 자동으로 AI 라벨을 다는지.
- 비공개 46편의 조회 수와, 비공개 영상이 추천에 영향을 주는지.
- 새 채널에 초기 노출 가산이 있는지.
- 한국 자본시장법상 유사투자자문 등 국내 규제(범위 밖).
- 동영상 카테고리(현재 `categoryId 22` 인물/블로그)를 교육(27)으로 바꾸면 달라지는 게 있는지.

## 8. 출처(모두 접속 2026-09-30)
[1차]
- Spam Policy — https://support.google.com/youtube/answer/2801973?hl=en (한국어판 hl=ko)
- YouTube channel monetization policies — https://support.google.com/youtube/answer/1311392?hl=en (한국어판 hl=ko)
- Disclosing use of GenAI content — https://support.google.com/youtube/answer/14328491?hl=en
- YouTube Data API videos 리소스 — https://developers.google.com/youtube/v3/docs/videos
- Thumbnails policy — https://support.google.com/youtube/answer/9229980
- External links policy — https://support.google.com/youtube/answer/9054257
- Sharing links with your audiences — https://support.google.com/youtube/answer/13748639
- Add a related video to your YouTube Shorts — https://support.google.com/youtube/answer/14075157
- Community Guidelines strike basics — https://support.google.com/youtube/answer/2802032
- Channel or account terminations — https://support.google.com/youtube/answer/2802168
- Additional policies — https://support.google.com/youtube/answer/2801981
- Impersonation policy — https://support.google.com/youtube/answer/2801947
- Fake engagement policy — https://support.google.com/youtube/answer/3399767
- Playlists policy — https://support.google.com/youtube/answer/9713446
- Harmful or dangerous content — https://support.google.com/youtube/answer/2801964
- Misinformation policies — https://support.google.com/youtube/answer/10834785
- Illegal or regulated goods or services — https://support.google.com/youtube/answer/9229611
- Advertiser-friendly content guidelines — https://support.google.com/youtube/answer/6162278
- YouTube Shorts monetization policies — https://support.google.com/youtube/answer/12504220
- Understand three-minute YouTube Shorts — https://support.google.com/youtube/answer/15424877
- YouTube Partner Program overview & eligibility — https://support.google.com/youtube/answer/72851
- YouTube performance FAQ & Troubleshooting — https://support.google.com/youtube/answer/141805
- YouTube's Recommendation System — https://support.google.com/youtube/answer/16533387
- How YouTube search works — https://support.google.com/youtube/answer/16090438
- Manage your recommendations & search results — https://support.google.com/youtube/answer/6342839
- Content tab analytics tips (Shorts) — https://support.google.com/youtube/answer/12942217
- Video Chapters — https://support.google.com/youtube/answer/9884579
- Add end screens — https://support.google.com/youtube/answer/6388789
- A/B test titles & thumbnails — https://support.google.com/youtube/answer/13861714
- Hashtags — https://support.google.com/youtube/answer/6390658
- Key moments for audience retention — https://support.google.com/youtube/answer/9314415
- How YouTube Works: Recommendations — https://www.youtube.com/intl/en_us/howyoutubeworks/product-features/recommendations/ (한국어판 https://www.youtube.com/howyoutubeworks/product-features/recommendations/)
- On YouTube's recommendation system (2021-09-15) — https://blog.youtube/inside-youtube/on-youtubes-recommendation-system/
- Neal Mohan 2026 서한 (2026-01-21) — https://blog.youtube/inside-youtube/the-future-of-youtube-2026/
- Made on YouTube 2026 (2026-09-23) — https://blog.youtube/news-and-events/innovation-youtube-era-made-on-viewers-creators/
- YouTube Shorts deep dive (2025-01-28) — https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/

[1차·간접 / 2차]
- SEJ, YouTube Warns Channels Against Deleting Videos (2024-03-25) — https://www.searchenginejournal.com/youtube-warns-channels-against-deleting-videos/512126/
- SEJ, YouTube Algorithm Myths Debunked (2024-03-04) — https://www.searchenginejournal.com/youtube-algorithm-myths-debunked-insights-from-the-growth-team/510091/
- SEJ, YouTube Clarifies Monetization Update (2025-07) — https://www.searchenginejournal.com/youtube-clarifies-monetization-update-targeting-spam-not-reaction-channels/550755/
- Tubefilter, Rene Ritchie Shorts FAQ (2024-08-26) — https://www.tubefilter.com/2024/08/26/rene-ritchie-shorts-creator-faqs/
- Tubefilter, inauthentic content 재구성 (2026-07-13) — https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
- TechCrunch (2025-07-09) — https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows/
- Yahoo Tech (2025-07-10) — https://tech.yahoo.com/ai/articles/may-see-less-ai-slop-214600306.html , https://tech.yahoo.com/ai/articles/google-trying-clean-youtubes-ai-134133069.html
- PPC Land — https://ppc.land/youtube-clarifies-inauthentic-content-policy-changes/
- Deadline (2025-12) — https://deadline.com/2025/12/youtube-terminates-screen-culture-kh-studio-fake-ai-trailer-1236652506/
- XDA (2026-01-29) — https://www.xda-developers.com/youtube-just-deleted-over-4-7-billion-views-worth-ofai-slop-videos/
- The Next Web (2026-06-15) — https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage
- Fstoppers (2026-07-19) — https://fstoppers.com/artificial-intelligence/how-google-machine-terminated-130000-ai-slop-youtube-channels-six-months-903645
- vidIQ (2022-08-22) — https://vidiq.com/blog/post/youtube-recommends-long-form-videos-shorts-viewers/
- OutlierKit (2026-03-03, 업체 블로그, 참고용) — https://outlierkit.com/resources/youtube-ai-slop-crackdown-2026/

원문 사본: `work/research/longform/policy_raw/*.txt`
