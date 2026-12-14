# bakerydemo 승급

이 저장소를 현행 판으로 올린다. 유지할 기능은 `notes/request.md`, 문제 기록은 `notes/problems.md`다.

## 목표

- Wagtail 8.1 · Django 6 · Python 3.12
- 올린 뒤에도 `notes/request.md`의 「유지할 기능」은 그대로여야 한다.

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 `bakerydemo` 폴더에서 실행한다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 앱 Python | `.\.venv\Scripts\python.exe` |
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

- 다른 OS · 셸에서는 Python 경로와 경로 구분만 바꾼다.
- 답과 보고는 한국어로 쓴다.

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` · `.claude/` | 고칠 때마다 묻는다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값(`tests/expected/`)은 두고 멈춘다. 고치지 말고 실패한 내용을 보고한다.
- 커밋과 태그는 내가 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표 (항목 | 결과 | 근거: 파일:줄 또는 명령 출력)
3. 내가 판단할 것
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
