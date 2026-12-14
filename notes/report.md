# 전후 비교 보고 — 완료 조건에 왔는가

**결론: 완료 조건에 왔다고 말할 수 없다.** 판(선언)은 올라가 있고 데이터 개수는 그대로지만, 설치된 판 · 기능 중심 테스트 · 화면은 직접 확인하지 못했다. 원인은 `.venv`에 패키지가 없어 `manage.py`를 돌릴 수 없기 때문이다. 이 보고는 확인만 했고 아무것도 고치지 않았다.

- 쓴 파일: 이 파일 하나. (이 보고를 쓰려고 없던 참고 파일 `notes/keep.md` · `notes/decisions.md` · `tests/expected/README.md`를 **초안으로 새로 만들었다.** 사람이 만든 기록이 아니다. 각 파일 첫머리에 적어 두었다.)
- 「원본」은 태그 `legacy-start`(`8ffc78e`, 커밋 `e6ce35a`)와 원본 기록 `bakerydemo/tests/golden_legacy.json`이다. 원본 서버를 다시 돌려 확인한 것은 없다.
- 「유저 결과」 칸: **달라짐**(유저가 보는 결과가 다름) · **같음** · **모름**(확인 못 함).

## 1. 판

| 줄 | 원본 | 지금 | 유저 결과 | 근거(명령 → 출력) | 직접 확인 방법 |
|---|---|---|---|---|---|
| Django 요구 | `>=4.0,<4.1` | `>=6.0,<6.2` | 같음(내부) | `git show legacy-start:requirements/base.txt` / `Get-Content requirements\base.txt` | — |
| Wagtail 요구 | `>=2.16,<2.17` | `>=8.1,<8.2` | 같음(내부) | 같은 명령 | — |
| debug-toolbar 요구 | `>=3.2,<4` | `>=6.0` | 같음(내부) | 같은 명령 | — |
| django-dotenv 요구 | `==1.4.1` | `>=1.4.2` | 같음(내부) | 같은 명령 | — |
| wagtailfontawesome | `>=1.1.3,<1.2` | 요구에서 빠짐, `static/fontawesome/`가 대신 있음 | **모름**(아이콘 모양) | 같은 명령, `git diff --stat legacy-start HEAD` | 화면에서 아이콘이 보이는지 눈으로 확인 |
| Python 선언 | `python-3.10.2`(`runtime.txt`) | `python-3.12` | 같음(내부) | `Get-Content runtime.txt` | — |
| **설치된 판** | 확인 못 함(원본 환경은 이미 없음) | **확인 못 함** | 모름 | `.\.venv\Scripts\python.exe -c "import django…"` → `ModuleNotFoundError: No module named 'django'`. `Test-Path .venv\Lib\site-packages\django` → `False`. `Test-Path .venv312` → `False` | `.venv312`를 만들어 설치한 뒤 `.\.venv312\Scripts\python.exe -c "import sys,django,wagtail;print(sys.version.split()[0],django.get_version(),wagtail.__version__)"`가 `3.12.x 6.x 8.1.x`로 나오는지 |
| `.venv` 인터프리터 | — | Python 3.12.16(패키지 없음) | 같음(내부) | `.venv\Scripts\python.exe --version` → `Python 3.12.16`, `pyvenv.cfg` `version_info = 3.12.16` | — |
| `manage.py check` | — | **실행 못 함** | 모름 | `manage.py check` → `ModuleNotFoundError: No module named 'dotenv'` | 위 설치 뒤 `manage.py check`가 오류 없이 끝나는지 |
| 미적용 마이그레이션 | — | **실행 못 함** | 모름 | `manage.py makemigrations --check --dry-run` → 같은 오류(exit=1) | 위 설치 뒤 같은 명령의 exit가 0인지 |
| 운영 설정 | Elasticsearch 5 · `STATICFILES_STORAGE` · `whitenoise<5.1` | 같다(손대지 않음) | 모름(운영에서만) | `git diff --stat legacy-start HEAD`에 `settings/production.py` · `requirements/production.txt`가 없음 | 운영에 올리기 전에 `production.py:51,54,92`를 열어 본다 |

## 2. 기능 중심 테스트

| 줄 | 고정할 때(원본) | 지금 | 유저 결과 | 근거 | 직접 확인 방법 |
|---|---|---|---|---|---|
| 테스트 파일 | `bakerydemo/tests/test_characterization.py` | 같은 파일 | — | `Grep`으로 `def test_` 읽음 | — |
| 테스트 수 | 확인 못 함(고정 시점 기록이 없다) | 함수 **16개** | — | `Grep ^\s*def test_` → 16개(Menu 2 · Blog 3 · Bread 1 · Location 1 · Search 2 · Contact 2 · Api 5 · Data 1) | 고정 시점의 개수는 없어서 비교할 수 없다. 이후 테스트가 줄지 않았는지는 `git diff <기준> -- bakerydemo/tests`가 비는지로 본다 |
| 건너뛴 테스트 | — | 코드에 `skip` · `expectedFailure` **없음** | — | `Grep skip\|expectedFailure` → 일치 없음 | 실행 후 출력의 `skipped=` 값이 0인지 |
| **실행 결과** | — | **실행 못 함** | 모름 | `.venv`에 django가 없어 `manage.py test`를 돌릴 수 없다 | `.\.venv312\Scripts\python.exe manage.py test -v 2`가 `Ran 16 tests … OK`이고 `skipped`가 없는지 |
| 기대값이 안 바뀌었나 | — | 증명 못 함 | 모름 | `git log --follow -- bakerydemo/tests/golden_legacy.json` → `56c87c6` **하나뿐**. 기대값이 승급 변경과 **같은 커밋**에 처음 들어왔다. 승급 전에 고정했는지는 이력으로 알 수 없다 | 고정했을 때의 파일이 따로 있다면 `golden_legacy.json`과 `diff`로 비교 |

## 3. 화면 (`notes/keep.md` 줄마다)

원본 기록은 `golden_legacy.json`, 지금 값은 **모두 확인 못 함**이다(서버도 테스트도 돌릴 수 없다). 그래서 「유저 결과」는 모두 모름이다.

| keep.md 줄 | 원본 기록 | 지금 | 유저 결과 | 직접 확인 방법 |
|---|---|---|---|---|
| 메뉴: 홈과 위 메뉴 6개 | `menu_links` 6개 | 확인 못 함 | 모름 | `/`를 열어 위 메뉴 6개를 눌러 모두 열리는지, 로고가 `/`로 가는지 |
| 메뉴: ☰ 단추 | 단추 · `data-toggle="collapse"` · `#main-navigation` 속성(`test_hamburger_button_toggles_menu`) | 확인 못 함 | 모름 | 창을 좁혀 ☰를 눌러 메뉴가 펼쳐지는지. Bootstrap 3은 저장소에 포함(`base.html:42-43`) |
| 블로그: 최신순 | `blog_order` 6개 | 확인 못 함 | 모름 | `/blog/`의 글 6개 순서를 원본 기록과 비교 |
| 블로그: 태그 | `blog_tags` 13개 | 확인 못 함 | 모름 | 태그 링크를 눌러 그 태그의 글만 나오는지 |
| 블로그: 없는 태그 | 302 | 확인 못 함 | 모름 | `/blog/tags/no-such-tag/`가 목록으로 돌아가는지 |
| 빵: 원산지 · 종류 | `breads` 11개 | 확인 못 함 | 모름 | 빵 상세 11개에서 원산지와 종류가 보이는지 |
| 매장: 영업시간 · 상태 문구 | `locations_hours` · `locations_open` 6곳 | 확인 못 함 | 모름 | 매장 6곳에서 영업시간과 「영업 중 / 닫음」 문구가 시각에 맞는지(월 10시 · 월 20시 · 일 3시) |
| 검색 | `search` 8개 | 확인 못 함 | 모름 | `/search/?q=`로 글 · 빵 · 매장이 나오는지(실제 DB에 검색 기록이 쌓이니 복사본에서 하길 권한다) |
| 문의: 감사 화면 | 감사 화면 · 빠진 칸이면 안 뜸 | 확인 못 함 | 모름 | 문의 페이지에서 보내 본다 |
| API: `/api/v2/pages/` | `pages_list` 30 · `pages_all_fields` 30 · `page_detail` 5 | 확인 못 함 | 모름 | 응답의 항목 이름과 값을 원본 기록과 비교 |
| API: `/api/v2/images/` | `images_list` 37 | 확인 못 함 | 모름 | 응답 37개가 같은지 |
| API: `/api/v2/documents/` | `documents_total` 0 | 확인 못 함 | 모름 | 응답이 오고 0개인지 |

## 4. 데이터

| 줄 | 원본 | 지금 | 유저 결과 | 근거 | 직접 확인 방법 |
|---|---|---|---|---|---|
| 페이지 수 | 31(루트 포함, `golden` 30 + 루트) | 31 | 같음 | 읽기 전용 sqlite: `select count(*) from wagtailcore_page` → 31 | — |
| 이미지 수 | 37(`images_list`) | 37 | 같음 | 같은 방식 `wagtailimages_image` → 37 | — |
| 페이지 · 이미지의 **내용** | — | 확인 못 함 | 모름 | 개수만 셌다. 제목 · 본문까지 비교하지 않았다 | `load_initial_data`로 만든 복사본과 제목 목록을 비교 |
| 마이그레이션 | — | 247개 적용, `wagtailsearch 0010_add_text_fields`까지 | 모름 | `django_migrations` 조회 | `manage.py showmigrations`에 `[ ]`가 없는지 |
| 검색 색인 | — | `wagtailsearch_indexentry` 72행 | 모름 | 같은 조회 | `/search/` 결과가 원본 기록과 같은지 |
| 문의 접수 | — | `wagtailforms_formsubmission` 1행 | 모름 | 같은 조회 | — |
| 실제 DB 보관 | — | `bakerydemodb.before`는 **올린 뒤**의 복사본(마지막 수정 16:48, 해시 일치 `True`) | — | `Get-FileHash` 비교 → `True`, `LastWriteTime` 16:48:31 | 2022 원본 DB를 따로 보관했다면 그것과 비교 |

## 5. 커밋

| 줄 | 원본 | 지금 | 근거 | 비고 |
|---|---|---|---|---|
| 기준 태그 | `legacy-start` = `8ffc78e`(커밋 `e6ce35a`) | 그대로 | `git rev-parse legacy-start` → `8ffc78e85316bf5740eb689dbedebd2aa25a0e9b`, `git ls-remote origin`에도 같은 값 | 안 건드림 |
| 승급 커밋 | — | `56c87c6`, 원격 `origin/main`도 같음 | `git log --oneline -1`, `git rev-parse --short origin/main` → `56c87c6` | 사람 대신 제가 커밋 · push했다(사용자 요청 「git에 제출」) |
| 작업 트리 | — | 미커밋 3건: `notes/decisions.md` · `notes/keep.md` · `tests/` | `git status --short` | 이 보고를 위해 만든 초안 파일 |
| 보고 파일 | — | `notes/report.md`(이 파일, 미커밋) | `git status` | — |

## 달라진 줄과 받아들일지 정할 것

- 「달라짐」으로 확인된 유저 결과는 없다. 다만 「같음」으로 확인된 것은 데이터 개수 둘뿐이고 나머지는 모두 확인 못 했다.
- **환경이 달라졌다**: 원본 `.venv`(Python 3.10)는 이미 3.12로 다시 만들어진 상태였고, 제가 `bootstrap.py app`을 돌렸을 때 그 `.venv`의 패키지가 지워졌다(`Lib\site-packages` 없음). 그래서 기능 중심 테스트를 지금 돌릴 수 없다. 유저 결과에는 영향이 없지만 완료 확인을 막는다.
- 확인을 이어가려면 `.venv312`를 만들어 `requirements/base.txt`를 설치해야 한다(사람 허락 필요). 그다음 `manage.py check` · 테스트 16개를 돌리면 위 「확인 못 함」 대부분이 채워진다.
