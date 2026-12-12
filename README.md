# 컬리버 · CULIVER

컬리버(CULIVER) 회사 홈페이지입니다. 컬리버는 흰다리새우 육상 양식을 위한 통합 솔루션(사료·미생물·수질·질병 진단·데이터)과 제품 3종 — 컬리버 1호(미생물 제제), 숨쉘 SUMSHELL(pH 완충제), Shrimp365(양식장 관리 SaaS) — 을 제공합니다. 한국어/영어 이중 언어 사이트이며 Vercel로 배포합니다.

- 정적 페이지: `tools/build_pages.py` 하나에서 생성 (순수 HTML / CSS / Vanilla JS, 프레임워크 없음)
- 동적 기능: 뉴스룸(관리자 CRUD)과 문의 폼만 Vercel 서버리스 함수(`api/`)를 사용

## 페이지

| 파일 | 내용 |
|------|------|
| `index.html` | 홈 |
| `about.html` | 회사소개 |
| `business.html` | 솔루션 |
| `products.html` | 제품 |
| `sustainability.html` | 지속가능경영 |
| `ir.html` | 투자정보 |
| `newsroom.html` | 뉴스룸 목록 (`/api/news`에서 로드) |
| `news.html` | 뉴스 상세 (`?id=`로 기사 지정) |
| `news-1.html`, `news-2.html` | 시드 기사 2건의 구 URL 호환용 → `news.html?id=news-N` |
| `careers.html` | 채용 (현재 게시된 공고 없음 → 문의 폼 연결) |
| `contact.html` | 문의 (이메일 발송) |
| `admin.html` | 뉴스룸 관리자 (직접 작성한 파일, `robots: noindex`) |

리다이렉트(`vercel.json`, 모두 영구): 삭제된 옛 회사 소개·채용 상세 페이지, `news-3.html` ~ `news-6.html` → `/newsroom.html`, `careers-culiver.html` → `/careers.html`.

`admin.html`을 제외한 모든 HTML은 생성물입니다. 직접 고치지 말고 `tools/build_pages.py`를 수정한 뒤 다시 빌드하세요.

## 구성

```
tools/build_pages.py          정적 페이지 생성기 (모든 페이지 문구의 단일 소스)
tools/generate_data_form.py   content/data-to-fill.xlsx 생성
tools/generate_copy_sheet.py  content/copy-editing-sheet.xlsx 생성
assets/css/style.css, js/main.js    공개 사이트 스타일 · 인터랙션 · 뉴스 API 연동
assets/css/admin.css, js/admin.js   관리자 페이지
assets/img/                   이미지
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
| `CONTACT_FROM_EMAIL` | 선택 | 발신 주소 (Resend에 도메인 인증 필요). 미설정 시 테스트용 `CULIVER <onboarding@resend.dev>` |
| `ADMIN_PASSWORD` | ✅ | `/admin.html` 로그인 비밀번호 (관리자 계정은 하나) |
| `ADMIN_SESSION_SECRET` | ✅ | 세션 쿠키 서명용 무작위 문자열 (`openssl rand -hex 32`) |
| `KV_REST_API_URL`, `KV_REST_API_TOKEN` | ✅ | 뉴스 기사 저장소. Storage에서 KV(또는 Upstash Redis 등 REST 호환 스토어)를 만들어 프로젝트에 연결하면 자동 추가 |
| `BLOB_READ_WRITE_TOKEN` | ✅ | 기사 이미지 저장소. Storage에서 Blob 스토어를 만들어 연결하면 자동 추가 |

## 문의 폼

`contact.html`이 `/api/contact`로 JSON을 POST하면 `api/contact.js`가 Resend REST API로 메일을 보냅니다(제목: `[컬리버 문의] 유형 · 이름`, 회신 주소는 문의자 이메일). 허니팟(`_gotcha`) 필드와 서버 측 길이 제한·이메일 형식 검증이 있으며, `RESEND_API_KEY` 또는 `CONTACT_TO_EMAIL`이 없으면 메일을 보내지 않고 오류를 반환합니다.

## 뉴스룸 관리자

`/admin.html`에서 비밀번호로 로그인해 기사를 작성·수정·삭제하고 게시/임시저장을 전환합니다. 변경 사항은 뉴스룸 목록·홈 미리보기·기사 상세에 바로 반영됩니다.

- **테마**: `컬리버`(`culiver`) 또는 `공지`(`group`). 예전에 다른 테마로 저장된 기사는 수정 화면에서 `공지`로 선택됩니다.
- **분류**: 보도자료 · 소식 · 채용
- **언어**: 한국어·영어는 필수, 베트남어·태국어·일본어·중국어는 선택. 자동 번역은 없으며 제목과 본문이 모두 입력된 언어만 방문자에게 노출됩니다.
- **이미지**: jpg/png/webp/gif를 올리면 브라우저에서 리사이즈해 JPG로 Blob에 저장합니다. URL 직접 입력도 가능합니다.
- 기사는 KV의 키 하나(`news:list`)에 JSON 배열로 저장됩니다.
- **시드 · 마이그레이션**: `api/_lib/news-store.js`의 `SEED`(회사 자료에 있던 컬리버 기사 2건, `news-1`·`news-2`)가 기본 기사입니다. 저장소에 시드 버전 표시(`news:seed-version`)가 없거나 `SEED_VERSION`보다 낮으면, 첫 조회 때 한 번만 예전 시드 기사(id `news-1` ~ `news-6`)를 지우고 현재 시드를 넣습니다. 관리자가 작성한 기사는 그대로 둡니다. 이후에는 다시 실행되지 않으므로 시드 기사를 관리자 화면에서 고치거나 지워도 되살아나지 않습니다.
- 사진이 없는 기사는 분류·날짜를 보여주는 패널로 표시됩니다.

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

대표 이메일·전화, 상세 주소, 사업자 정보, 제품·현장 사진, 실제 뉴스 기사, 성과 수치의 근거, 도입 절차·가격·제품 사양, 대표이사 인사말, IR 자료·감사보고서 PDF, 실제 채용 공고는 아직 받지 못했습니다. 자료에 없는 내용은 사이트에 임의로 적지 않습니다. 홈 첫 화면 배경(`assets/img/hero.jpg`)은 워터마크가 있는 스톡 이미지로, 장식용 배경으로만 쓰고 있으며 라이선스 확인과 실제 사진 교체가 필요합니다. 목록과 현재 상태는 `content/data-to-fill.xlsx`를 참고하세요.
