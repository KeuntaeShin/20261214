# 전후 비교 보고 — 완료 조건에 왔는가

**결론: 판 · 기능 중심 테스트(17개 통과) · 데이터 개수는 확인했다. 눈으로 본 화면, 데이터 내용, 기대값이 승급 전 출력이라는 점은 확인하지 못했다. 「완료」로 받아들일지는 사용자가 정한다.**

이 보고는 확인만 했다. 앱 코드 · 테스트 · 기대값 · 실제 DB는 고치지 않았다. 이 파일은 현재 상태를 다시 실행해 처음부터 새로 썼다.

## 읽는 법

- 「원본」 = 태그 `legacy-start`(`8ffc78e`)와 원본 기록 `bakerydemo/tests/golden_legacy.json`. 원본 서버를 다시 돌려 확인한 것은 없다.
- 「지금」 = 커밋 `ff168ad`(`origin/main`과 같음) 상태. 근거 명령은 `.venv312`(Python 3.12.16)에서 이번에 다시 실행했다.
- 「유저 결과」: **달라짐**(유저가 보는 결과가 다름) · **같음** · **모름**(확인 못 함). 달라짐으로 확인된 줄은 없다.
- 판단 기준은 `notes/decisions.md`(사용자의 판단), 지킬 기능은 `notes/keep.md`와 `notes/request.md`다. `keep.md` · `tests/expected/README.md`는 Claude가 초안으로 만들었다.
- 화면은 서버를 띄워 눈으로 본 것이 아니라 Django 테스트 클라이언트 응답으로 확인했다. 서버는 실제 DB에 검색 기록을 쌓을 수 있어 띄우지 않았다.

## 1. 판

| 줄 | 원본 | 지금 | 유저 결과 | 근거(명령 → 출력) | 직접 확인 방법 |
|---|---|---|---|---|---|
| Django 요구 | `>=4.0,<4.1` | `>=6.0,<6.2` | 같음(내부) | `git show legacy-start:requirements/base.txt` / `Get-Content requirements\base.txt` | — |
| Wagtail 요구 | `>=2.16,<2.17` | `>=8.1,<8.2` | 같음(내부) | 같은 명령 | — |
| debug-toolbar 요구 | `>=3.2,<4` | `>=6.0` | 같음(내부) | 같은 명령 | — |
| django-dotenv 요구 | `==1.4.1` | `>=1.4.2` | 같음(내부) | 같은 명령 | — |
| wagtailfontawesome | `>=1.1.3,<1.2` | 요구에서 빠지고 `static/fontawesome/`가 대신 있음 | **모름**(아이콘 모양) | 같은 명령, `git diff --stat legacy-start HEAD` | 화면에서 아이콘이 보이는지 확인 |
| Python 선언 | `python-3.10.2` | `python-3.12` | 같음(내부) | `Get-Content runtime.txt` | — |
| **설치된 판** | 확인 못 함(원본 환경은 이미 없음) | Python 3.12.16 · Django 6.1.4 · Wagtail 8.1.1 | 같음(내부) | `.venv312\Scripts\python.exe -c "import sys,django,wagtail;…"` → `3.12.16 6.1.4 8.1.1` | — |
| `manage.py check` | — | 통과 | 같음(내부) | → `System check identified no issues (0 silenced).` | — |
| 미적용 마이그레이션 | — | 없음 | 같음(내부) | `manage.py makemigrations --check --dry-run` → `No changes detected` | — |
| 운영 설정 | Elasticsearch 5 · `STATICFILES_STORAGE` · `whitenoise<5.1` | 손대지 않음 | **모름**(운영에서만) | `git diff --stat legacy-start HEAD`에 `settings/production.py` · `requirements/production.txt` 없음 | 운영 전에 `production.py:51,54,92`를 연다. 이 판에서 깨질 가능성이 크다(추측) |

## 2. 기능 중심 테스트

| 줄 | 고정할 때(원본) | 지금 | 유저 결과 | 근거 | 직접 확인 방법 |
|---|---|---|---|---|---|
| **실행 결과** | 고정 시점 기록 없음 | 17개 통과, 실패 0 | 같음 | `manage.py test` → `Ran 17 tests in 20.386s` / `OK` | 같은 명령 |
| 테스트 수 | 확인 못 함 | 17개 | — | `Select-String … "^\s+def test_"` → 17 | 줄었는지는 고정 시점의 개수가 없어 **비교할 수 없다** |
| 건너뛴 테스트 | — | 0 | — | `Select-String bakerydemo\tests\*.py -Pattern "skip\|expectedFailure"` → 0건. 출력에 `skipped=` 없음 | — |
| 기대값이 안 바뀌었나 | — | **증명 못 함** | 모름 | `git log --oneline --follow -- bakerydemo/tests/golden_legacy.json` → `56c87c6` 하나뿐(승급 변경과 같은 커밋). `legacy-start`에는 tests가 없다 | 고정했을 때의 파일이 따로 있으면 `diff`. 또는 `.venv-legacy`로 원본을 돌려 값을 다시 뽑아 비교 |
| 실제 DB가 안 바뀌었나 | — | 그대로 | — | `Get-FileHash bakerydemodb` 테스트 전 · 후 같음(`F4DEE660…B5D6`). 테스트는 메모리 DB를 쓴다 | — |

## 3. 화면 (`notes/keep.md` 줄마다)

테스트가 화면 응답을 `golden_legacy.json`과 비교해 통과했다. 글자 · 값의 확인이며 **눈으로 본 모양**은 아니다.

| keep.md 줄 | 원본 기록 | 지금 | 유저 결과 | 근거(테스트) | 직접 확인 방법 |
|---|---|---|---|---|---|
| 메뉴: 위 메뉴 6개 | `menu_links` 6 | 통과 | 같음(값) | `test_top_menu_reaches_every_screen` | `/`에서 위 메뉴 6개를 눌러 본다 |
| 메뉴: ☰ 단추 | 단추 · `data-toggle="collapse"` · `#main-navigation` | 통과 | **모름**(실제로 펼쳐지는지) | `test_hamburger_button_toggles_menu`(HTML 속성만 본다) | 창을 좁혀 ☰를 눌러 펼쳐지는지 |
| 블로그: 최신순 | `blog_order` 6 | 통과 | 같음(값) | `test_post_order_is_newest_first` | `/blog/` |
| 블로그: 태그 | `blog_tags` 13 | 통과 | 같음(값) | `test_tag_shows_only_its_posts` | 태그 링크 |
| 블로그: 없는 태그 | 302 | 통과 | 같음 | `test_unknown_tag_redirects_to_index` | `/blog/tags/no-such-tag/` |
| 빵: 원산지 · 종류 | `breads` 11 | 통과 | 같음(값) | `test_each_bread_shows_origin_and_type` | 빵 상세 |
| 매장: 영업시간 · 상태 | `locations_hours` · `locations_open` 6 | 통과 | 같음(값) | `test_hours_and_open_status` | 매장 6곳 |
| 검색 | `search` 8 | 통과 | 같음(값) | `test_search_finds_posts_breads_and_locations` · `test_search_page_lists_results` | `/search/?q=`(실제 DB에 기록이 쌓이니 복사본에서) |
| 문의: 감사 화면 | 감사 화면 · 빠진 칸이면 안 뜸 | 통과 | 같음 | `test_sending_shows_thank_you` · `test_missing_field_does_not_show_thanks` | 문의 페이지에서 보내 본다 |
| API: pages | `pages_list` 30 · `pages_all_fields` 30 · `page_detail` 5 | 통과 | 같음(값) | `test_pages_list_names_and_values` · `test_pages_all_fields` · `test_page_detail` | 응답을 원본 기록과 비교 |
| API: images | `images_list` 37 | 통과 | 같음(값) | `test_images_list` | — |
| API: documents | `documents_total` 0 | 통과 | 같음 | `test_documents_endpoint_answers` | — |
| keep.md 「추가 후보」(홈 · breadcrumb · 페이지 나눔 · 표준 페이지 · 갤러리 · 푸터 · sitemap · 404/500) | 원본 기록 없음 | 테스트 없음 | **모름** | 17개 테스트 이름에 없다 | 화면에서 눈으로 확인 |

## 4. 데이터

| 줄 | 원본 | 지금 | 유저 결과 | 근거 | 직접 확인 방법 |
|---|---|---|---|---|---|
| 페이지 수 | 31(`golden` 30 + 루트) | 31 | 같음 | 읽기 전용 sqlite `select count(*) from wagtailcore_page` → 31 (이번에 다시 조회하지 않음, 이전 확인) | — |
| 이미지 수 | 37(`images_list`) | 37 | 같음 | `wagtailimages_image` → 37 (이전 확인) | — |
| 시험 데이터 적재 | — | 통과 | 같음 | `test_fixture_pages_and_images_loaded` | — |
| 페이지 · 이미지의 **내용** | — | 확인 못 함 | 모름 | 개수만 셌다 | 복사본에 `load_initial_data` 후 제목 목록 비교 |
| 마이그레이션 | — | 실제 DB 247개 적용 상태(이전 확인), 새 DB는 전부 적용됨(테스트 DB 생성 성공) | 모름 | `django_migrations` 조회(이전) | 실제 DB에 `manage.py showmigrations`로 `[ ]`가 없는지 |
| 검색 색인 | — | 실제 DB `wagtailsearch_indexentry` 72행 | 모름 | 읽기 전용 조회(이전) | `/search/` 결과가 원본 기록과 같은지 |
| 실제 DB 보관 | — | `..\bakerydemodb.before`는 **올린 뒤**의 복사본(해시 일치, 16:48) | — | `Get-FileHash` 비교 | 2022 원본 DB를 따로 보관했다면 그것과 비교 |

## 5. 커밋

| 줄 | 원본 | 지금 | 근거 | 비고 |
|---|---|---|---|---|
| 기준 태그 | `legacy-start` = `8ffc78e` | 그대로 | `git rev-parse legacy-start HEAD origin/main` → `8ffc78e…` / `ff168ad…` / `ff168ad…` | 안 건드림 |
| 승급 · 메모 커밋 | — | `56c87c6` · `f4b15f8` · `540b83e` · `9d4eb44` · `ff168ad` | `git log --oneline` | 사용자 요청으로 Claude가 커밋 · push했다. 태그는 만들지 않았다 |
| 작업 트리 | — | 이 파일을 쓰기 전까지 깨끗함 | `git status --short` 출력 없음 | — |

## 6. 판단 대조 (`notes/decisions.md` 7줄 ↔ 실제)

| # | 사용자의 판단 | 실제 | 지켰나 | 근거 | 직접 확인 방법 |
|---|---|---|---|---|---|
| 1 | 목표 Wagtail 8.1 · Django 6 · Python 3.12, 한 번에 올린다 | Wagtail 8.1.1 · Django 6.1.4 · Python 3.12.16 | 지켰다 | 「1. 판」의 `import` 출력 | — |
| 2 | 테스트가 실패하면 테스트와 기대값은 두고 멈춘다 | 실패가 없었고 테스트 · 기대값 파일은 바뀌지 않았다 | 지켰다 | 17개 통과, `git status` 깨끗함 | — |
| 3 | 기대값은 2022 원본이 실제로 낸 출력이다 | 승급 전 출력임을 **증명하지 못함** | **모름** | `golden_legacy.json`이 `56c87c6`(승급 변경과 같은 커밋)에 처음 들어옴 | 원본을 `.venv-legacy`로 돌려 값을 다시 뽑아 비교 |
| 4 | `.venv312`는 키트 Python 3.12로 만든다. 원본 `.venv`와 `legacy-start`는 건드리지 않는다 | `.venv312`는 키트 3.12.16으로 만들었다. `legacy-start`는 그대로. **`.venv`는 건드렸다** — Claude가 `bootstrap.py app`을 돌려 패키지가 지워졌다 | **절반만** | `git rev-parse legacy-start` → `8ffc78e…`, `Test-Path .venv\Lib\site-packages\django` → `False`(이전 확인) | 필요하면 `.venv`에 `requirements/base.txt`를 다시 설치 |
| 5 | 실제 DB는 서버를 끈 뒤 올린다. 백업은 저장소 밖에 둔다 | 서버는 껐고 백업은 저장소 밖에 있다. 그러나 백업은 **올린 뒤**의 복사본이다 | **절반만** | `Get-FileHash` 두 파일 일치, 247개 적용 상태 | 2022 원본 DB가 있으면 그것이 승급 전 백업이다 |
| 6 | 커밋과 태그는 사람이 한다(「git에 제출」 요청은 예외) | 커밋은 Claude가 했고 태그는 없다 | 요청에 따른 예외 | `git log --oneline` | — |
| 7 | 이력이 섞여도 되고 `app`은 `app` 브랜치에 올린다 | 원격 `main` = bakerydemo, `app` = 오늘의 빵 | 지켰다 | `git ls-remote origin`(이전 확인) | — |

## 달라진 줄과 받아들일지 정할 것

- 유저가 보는 결과가 「달라짐」으로 확인된 줄은 없다.
- **정할 것 1 — 기대값의 출처**: 통과해도 승급 전 값이라는 증명이 없다(판단 3).
- **정할 것 2 — 눈으로 보기**: ☰ 단추 동작, 아이콘, 추가 후보 화면은 테스트가 보지 못한다.
- **정할 것 3 — 실제 DB와 운영 설정**: 실제 DB는 이미 승급된 상태이고 승급 전 백업이 없다(판단 5). `production.py`의 설정은 손대지 않았다.
- **알림**: 판단 4가 어긋난 것(`.venv` 패키지 삭제)은 Claude의 실수다. 유저 결과에는 영향이 없다.
