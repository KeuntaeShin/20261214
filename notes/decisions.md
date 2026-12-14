# 판단 기록

| # | 판단 | 출처(대화) | 확정 |
|---|---|---|---|
| 1 | 목표는 Wagtail 8.1 · Django 6 · Python 3.12, 한 번에 올린다 | `CLAUDE.md` 「목표」 · 「공통 규칙」 | |
| 2 | 테스트가 실패하면 테스트와 기대값은 두고 멈춘다 | `CLAUDE.md` 「공통 규칙」 | |
| 3 | 기대값은 업무 규칙이 아니라 2022 원본이 실제로 낸 출력이다 | 「기능 중심 테스트」 요청 | |
| 4 | 새 가상환경 `.venv312`는 키트 Python 3.12로 만든다. 원본 `.venv`와 태그 `legacy-start`는 건드리지 않는다 | 「한 번에 올려 줘」 요청 | |
| 5 | 실제 DB(`bakerydemodb`)는 서버를 끈 뒤 올린다. 백업은 저장소 밖(`..\bakerydemodb.before`)에 둔다 | 「서버를 끄고 DB를 복사」 요청 | |
| 6 | 커밋과 태그는 사람이 한다. 단, 「git에 제출해 줘」 요청으로 `bakerydemo`는 `56c87c6`을 커밋 · push했고 `app`은 원격 브랜치 `app`으로 push했다 | `CLAUDE.md` · 제출 요청 | |
| 7 | 이력이 섞여도 되고, `app`은 같은 저장소의 `app` 브랜치에 올린다 | 「이력이 섞어도 되지 않나?」 | |

## 사실 기록 (판단이 아니라 일어난 일)

- 오늘 `bootstrap.py app`을 돌렸을 때 `.venv`를 지우다 중간에 멈췄다. 그 뒤 `.venv`에 `Lib\site-packages`가 없다(`import django`가 `ModuleNotFoundError`).
- `bakerydemodb.before`는 올리기 전이 아니라 이미 마이그레이션이 적용된(247개) 뒤의 복사본이다(마지막 수정 16:48).
