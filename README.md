# 컬리버 · CULIVER

컬리버(CULIVER) 회사 홈페이지입니다. 컬리버는 흰다리새우 육상 양식을 위한 통합 솔루션(사료·미생물·수질·질병 진단·데이터)과 제품 3종 — 컬리버 1호(미생물 제제), 숨쉘 SUMSHELL(pH 완충제), Shrimp365(양식장 관리 SaaS) — 을 제공합니다. 한국어/영어 이중 언어 사이트이며 Vercel로 배포합니다.

- 정적 페이지: `tools/build_pages.py` 하나에서 생성 (순수 HTML / CSS / Vanilla JS, 프레임워크 없음)
- 동적 기능: 뉴스룸(관리자 CRUD)과 문의 폼만 Vercel 서버리스 함수(`api/`)를 사용

## 디자인 — "설계도"

밝은 종이 바탕 위에 선으로 그린 기술 도면처럼 구성했습니다. 사진은 쓰지 않습니다.

- **수조 개념도**: 홈 첫 화면의 중심 그림입니다. `tools/build_pages.py`의 `tank_symbol()`이 좌표 계산으로 그리는 등각 투영 SVG 하나를 페이지마다 `<symbol id="tank">`로 한 번 넣고 `<use>`로 불러 씁니다(홈 첫 화면 · 홈의 확대 보기 · 솔루션 페이지의 배치도와 상세 다섯 장 · 제품 페이지의 요소 표시). 도면 안에는 글자가 없고, 번호·이름·라벨은 모두 HTML로 위에 얹기 때문에 화면 폭과 관계없이 글자 크기가 유지되고 한/영 전환이 됩니다. 강조색은 CSS 변수(`--s-feed` 등)가 `<use>` 안으로 상속되는 방식으로 바꿉니다.
- **색**: 종이 `#F4F2EC`, 띠 종이 `#EAE7DD`, 잉크 `#0F4C55`, 본문 `#102E33`, 보조 `#4A6266`, 물 `#D3E5E2`, 어두운 띠 `#0C3A41`. 강조색은 `#C2410C` 하나이고(어두운 띠 위에서는 `#FF9457`) 활성 번호, 핵심 수치, 실행 버튼에만 씁니다. 종이 위 작은 글자에는 대비를 맞춘 `#A63A0B`(`--accent-text`)를 씁니다.
- **글꼴**: 제목 Gothic A1 300(제목 안에서 강조할 낱말과 소제목·라벨은 500), 본문 Pretendard, 수치·로고 Archivo, 번호·날짜 IBM Plex Mono. Gothic A1 · Archivo · IBM Plex Mono는 Google Fonts, Pretendard는 jsDelivr에서 `font-display: swap`으로 불러옵니다.
- **구성 요소**: 카드 대신 가는 선 목록(`.hl`, `.kv`, `.nrows`), 치수선 수치(`.dim`), 도면 틀(`.pane`), 일주일 주기표(`.week`), 연혁 타임라인(`.tl`), 매출 목표 선 도표(`.tg`).
- 도면과 도표는 개념도입니다. 측정값이나 설비 사양을 나타내지 않으며 화면에 "개념도 · 축척 없음", "예시"라고 적혀 있습니다.
- 헤더에는 솔루션 · 제품 · 회사소개 · 투자정보 · 뉴스룸, KO/EN, 도입 상담 버튼이 있고, 지속가능경영 · 채용 · 문의는 푸터와 모바일 메뉴에서 갈 수 있습니다.
- JavaScript가 실행되지 않아도 모든 본문이 보입니다(스크롤 등장 효과 없음). `prefers-reduced-motion`이면 도면 확대와 지시선 움직임을 끕니다.

## 페이지

| 파일 | 내용 |
|------|------|
| `index.html` | 홈 (수조 개념도, 다섯 요소, 제품, 주기표, 소식, 도입 상담 폼) |
| `about.html` | 회사소개 |
| `business.html` | 솔루션 |
| `products.html` | 제품 |
| `sustainability.html` | 지속가능경영 |
| `ir.html` | 투자정보 |
| `newsroom.html` | 뉴스룸 목록 (`/api/news`에서 로드) |
| `news.html` | 뉴스 상세 (`?id=`로 기사 지정) |
| `news-1.html`, `news-2.html` | 시드 기사 2건의 구 URL 호환용 → `news.html?id=news-N` |
| `careers.html` | 채용 (현재 게시된 공고 없음 → 문의 폼 연결) |
| `contact.html` | 문의 (이메일 발송, `?type=`으로 문의 유형 미리 선택) |
| `admin.html` | 뉴스룸 관리자 (직접 작성한 파일, `robots: noindex`) |

리다이렉트(`vercel.json`, 모두 영구): 삭제된 옛 회사 소개·채용 상세 페이지, `news-3.html` ~ `news-6.html` → `/newsroom.html`, `careers-culiver.html` → `/careers.html`.

`admin.html`을 제외한 모든 HTML은 생성물입니다. 직접 고치지 말고 `tools/build_pages.py`를 수정한 뒤 다시 빌드하세요.

`assets/css/style.css`나 `assets/js/main.js`를 고친 뒤에도 반드시 다시 빌드하세요. `vercel.json`이 `/assets/`를 1년 동안 변하지 않는 파일로 캐시하게 하므로, 생성기가 두 파일의 주소 뒤에 내용 해시(`?v=…`)를 붙여 바뀐 파일을 새 주소로 내보냅니다. 손으로 쓴 `admin.html`도 같은 이유로 빌드할 때 `assets/css/admin.css`와 `assets/js/admin.js` 두 참조의 `?v=…`만 새 해시로 바뀝니다(나머지 내용은 그대로). `admin.css`나 `admin.js`를 고친 뒤에도 다시 빌드하세요.

## 구성

```
tools/build_pages.py          정적 페이지 생성기 (모든 페이지 문구와 수조 도면의 단일 소스)
tools/generate_data_form.py   content/data-to-fill.xlsx 생성
tools/generate_copy_sheet.py  content/copy-editing-sheet.xlsx 생성
assets/css/style.css, js/main.js    공개 사이트 스타일 · 인터랙션 · 뉴스 API 연동
assets/css/admin.css, js/admin.js   관리자 페이지
api/contact.js                문의 폼 → Resend 이메일 발송
api/news/index.js, [id].js    뉴스 CRUD API
api/admin/login.js, logout.js, me.js, upload.js   관리자 세션 · 이미지 업로드
api/_lib/                     kv.js · blob.js · auth.js · news-store.js
content/                      전달용 엑셀 양식
vercel.json                   자산 캐시 헤더, 삭제된 옛 URL의 영구 리다이렉트
package.json                  @vercel/blob (이미지 업로드에만 사용)
```

## 빌드 · 로컬 실행

```bash
python3 tools/build_pages.py     # HTML 재생성 (표준 라이브러리만 사용)
python3 -m http.server 8000      # 정적 페이지 확인 → http://localhost:8000
```

뉴스룸·관리자·문의 폼까지 로컬에서 확인하려면 `vercel dev`를 사용하세요.

## 배포 (Vercel)

빌드 단계가 없는 정적 사이트 + 서버리스 함수입니다. Vercel에서 저장소를 Import하고 Framework Preset은 **Other**, Build/Output 설정은 비워 둡니다. 이후 `main`에 푸시하면 자동으로 재배포됩니다.

## 환경 변수

Vercel → Project → Settings → Environment Variables. 변경 후에는 재배포가 필요합니다.

| 변수 | 필수 | 용도 |
|------|------|------|
| `RESEND_API_KEY` | ✅ | 문의 폼 메일 발송용 [Resend](https://resend.com) API 키 |
| `CONTACT_TO_EMAIL` | ✅ | 문의를 수신할 이메일 주소 |
| `ANTHROPIC_API_KEY` | 자동 번역 사용 시 | 관리자에서 한국어 글을 저장할 때 다른 언어를 자동 번역하는 데 쓰는 [Claude API](https://platform.claude.com) 키. 없으면 자동 번역만 꺼지고, 영어를 직접 입력해야 저장됩니다. |
| `CONTACT_FROM_EMAIL` | 선택 | 발신 주소 (Resend에 도메인 인증 필요). 미설정 시 테스트용 `CULIVER <onboarding@resend.dev>` |
| `ADMIN_PASSWORD` | ✅ | `/admin.html` 로그인 비밀번호 (관리자 계정은 하나) |
| `ADMIN_SESSION_SECRET` | ✅ | 세션 쿠키 서명용 무작위 문자열 (`openssl rand -hex 32`) |
| `KV_REST_API_URL`, `KV_REST_API_TOKEN` | ✅ | 뉴스 기사 저장소. Storage에서 KV(또는 Upstash Redis 등 REST 호환 스토어)를 만들어 프로젝트에 연결하면 자동 추가 |
| `BLOB_READ_WRITE_TOKEN` | ✅ | 기사 이미지 저장소. Storage에서 Blob 스토어를 만들어 연결하면 자동 추가 |

## 문의 폼

폼은 두 곳에 있고 구현은 하나입니다(`build_pages.py`의 `contact_form()`, `main.js`의 `setupForm()`). `contact.html`은 이름 · 이메일 · 회사·소속 · 문의 유형 · 내용을 받고, 홈의 도입 상담 폼은 이름 · 이메일 · 양식장 정보(선택) · 내용을 받습니다. 홈 폼의 문의 유형은 `도입 상담`으로 고정되고, 양식장 정보는 API에 해당 필드가 없어 내용 맨 앞에 `[양식장 정보] …` 한 줄로 붙여 보냅니다. 이름 · 이메일 · 내용은 브라우저에서 먼저 확인하고(안내 문구는 현재 언어로 표시) 서버에서 다시 검증합니다.

폼이 `/api/contact`로 JSON을 POST하면 `api/contact.js`가 Resend REST API로 메일을 보냅니다(제목: `[컬리버 문의] 유형 · 이름`, 회신 주소는 문의자 이메일). 허니팟(`_gotcha`) 필드와 서버 측 길이 제한·이메일 형식 검증이 있으며, `RESEND_API_KEY` 또는 `CONTACT_TO_EMAIL`이 없으면 메일을 보내지 않고 오류를 반환합니다.

## 뉴스룸 관리자

`/admin.html`에서 비밀번호로 로그인해 기사를 작성·수정·삭제하고 게시/임시저장을 전환합니다. 변경 사항은 뉴스룸 목록·홈 미리보기·기사 상세에 바로 반영됩니다.

- **테마**: `컬리버`(`culiver`) 또는 `공지`(`notice`). 예전에 다른 테마로 저장된 기사는 수정 화면에서 `공지`로 선택됩니다.
- **분류**: 보도자료 · 소식 · 채용
- **언어**: 한국어만 쓰고 저장하면 비어 있는 언어(영어·베트남어·태국어·일본어·중국어)를 `api/admin/translate.js`가 언어별로 한 번씩 Claude API(`claude-opus-5-5`)를 호출해 번역하고 폼에 채운 뒤 저장합니다. 직접 입력한 언어는 덮어쓰지 않으며, "한국어 기준으로 번역 채우기" 버튼으로만 다시 번역합니다. 영어 번역이 실패하면 저장하지 않고, 나머지 언어가 실패하면 그 언어만 비운 채 저장합니다. 제목과 본문이 모두 있는 언어만 방문자에게 노출됩니다.
- **이미지**: jpg/png/webp/gif를 올리면 브라우저에서 리사이즈해 JPG로 Blob에 저장합니다. URL 직접 입력도 가능합니다.
- 기사는 KV의 키 하나(`news:list`)에 JSON 배열로 저장됩니다.
- **시드 · 마이그레이션**: `api/_lib/news-store.js`의 `SEED`(회사 자료에 있던 컬리버 기사 2건, `news-1`·`news-2`)가 기본 기사입니다. 저장소에 시드 버전 표시(`news:seed-version`)가 없거나 `SEED_VERSION`보다 낮으면, 첫 조회 때 한 번만 예전 시드 기사(id `news-1` ~ `news-6`)를 지우고 현재 시드를 넣습니다. 관리자가 작성한 기사는 그대로 둡니다. 이후에는 다시 실행되지 않으므로 시드 기사를 관리자 화면에서 고치거나 지워도 되살아나지 않습니다.
- 목록(뉴스룸, 홈)은 사진 없이 날짜 · 분류 · 제목 행으로 표시됩니다. 기사에 사진이 있으면 상세 화면의 제목 아래에 나옵니다. 파일명만 적힌 사진은 `assets/img/` 아래에서 찾으므로(현재 이 폴더는 없음) 관리자 화면의 업로드나 전체 URL을 쓰세요.

KV·Blob 환경 변수 없이 `vercel dev`로 실행하면 메모리 저장소와 data URI로 대체되어 관리자 화면을 바로 시험할 수 있습니다. 서버를 재시작하면 초기화되므로 운영 환경에서는 반드시 두 저장소를 연결하세요.

## 전달용 엑셀 양식 (`content/`)

```bash
pip install -r tools/requirements-dev.txt   # 최초 1회 (beautifulsoup4, openpyxl)
python3 tools/generate_data_form.py         # content/data-to-fill.xlsx
python3 tools/build_pages.py && python3 tools/generate_copy_sheet.py   # content/copy-editing-sheet.xlsx
```

- **`data-to-fill.xlsx`** — 사이트 데이터 가운데 이미 반영된 항목(반영됨), 아직 받아야 하는 항목(필요), 보완 항목(선택)을 정리한 입력 양식입니다. 내용은 `tools/generate_data_form.py`에 직접 적혀 있습니다.
- **`copy-editing-sheet.xlsx`** — 생성된 HTML에서 한글/영문 문구를 뽑아 페이지별 탭으로 정리한 문구 검토 시트입니다. 추출만 하므로, 채워진 시트를 반영하려면 `tools/build_pages.py`의 문자열을 고친 뒤 다시 빌드해야 합니다. 뉴스 기사는 이 시트가 아니라 관리자 페이지에서 관리합니다.

## 아직 채워지지 않은 정보

대표 이메일·전화, 상세 주소, 사업자 정보, 제품·현장 사진, 실제 뉴스 기사, 성과 수치의 근거, 도입 절차·가격·제품 사양, 대표이사 인사말, IR 자료·감사보고서 PDF, 실제 채용 공고는 아직 받지 못했습니다. 자료에 없는 내용은 사이트에 임의로 적지 않습니다. 사이트에는 사진이 없습니다(예전 홈 배경이던 스톡 이미지는 삭제했습니다). 목록과 현재 상태는 `content/data-to-fill.xlsx`를 참고하세요.
