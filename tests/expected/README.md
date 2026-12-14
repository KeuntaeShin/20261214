# 원본 기록 (tests/expected)

> **새로 쓴 값이 아니다.** 2022 원본이 실제로 낸 출력은 `bakerydemo/tests/golden_legacy.json` 하나에 있고, 이 폴더에는 그 파일을 가리키는 설명만 둔다. 값을 이 폴더로 옮기거나 다시 지어내지 않는다.
> 이 파일은 Claude가 `golden_legacy.json`의 키와 개수를 읽어 정리했다(`manage.py`로 원본 서버를 다시 돌려 확인한 것은 아니다).

| 키 | 모양 | 개수 | 지키는 기능 |
|---|---|---|---|
| `menu_links` | 목록 | 6 | 메뉴 |
| `blog_order` | 목록 | 6 | 블로그 목록 순서 |
| `blog_tags` | 태그 → 글 목록 | 13 | 블로그 태그 |
| `breads` | slug → (원산지, 종류) | 11 | 빵 |
| `locations_hours` | 매장 → 영업시간 | 6 | 매장 영업시간 |
| `locations_open` | 매장 → 시각별 (영업 중, 닫음) | 6 | 매장 영업 상태 문구 |
| `search` | 검색어 → 결과 | 8 | 검색 |
| `pages_list` | API 페이지 목록 | 30 | 외부 연동 API |
| `pages_all_fields` | API 전체 필드 | 30 | 외부 연동 API |
| `page_detail` | API 상세 | 5 | 외부 연동 API |
| `images_list` | API 이미지 목록 | 37 | 외부 연동 API · 데이터 |
| `documents_total` | 숫자 | 0 | 외부 연동 API |

- 이 기록을 고르는 쪽은 사람이다. 위 개수는 파일에서 읽은 것이고, 값 자체의 옳고 그름은 확인하지 않았다.
- `golden_legacy.json`은 커밋 `56c87c6`(승급 변경과 같은 커밋)에서 처음 저장소에 들어왔다. 고정한 시점이 승급 전이었는지는 저장소 이력만으로 증명되지 않는다.
