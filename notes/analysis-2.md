# 분석 2 — 골드 회원 금액이 화면마다 다르다

> 담당 서브에이전트의 분석을 메인이 옮겨 적었다. `catalog/shop_views.py:19` · `:70` · `:92`와 `templates/partials/header_extra.html:11`은 메인이 직접 열어 확인했다. 검증 기준의 「원인 분석 추천안」 · 「영향 범위」(`harness/CONTRACT-2.md` 「문제 기록」)가 정본이다.

## 원인

회원가 계산이 화면마다 따로 있다. 같은 뿌리에서 증상이 둘 나온다.

- **금액이 다르다**: 장바구니(`shop_views.py:70`)만 10원 자리 **반올림**(`ROUND_HALF_UP`), 상세(`:17-19`) · 목록(`templatetags/member.py:16-18`) · 주문(`:92`)은 **버림**이다. 규칙 P2는 버림이다(`rules-2` 「용어」).
- **15%가 따라가지 않는다**: 장바구니(`:70`)와 주문(`:92`)은 `0.9`를, 배너(`header_extra.html:11`)는 「10%」를 직접 적어 설정(`MEMBER_DISCOUNT_RATES`, `bakery/settings.py:69`)을 읽지 않는다. 상세와 목록만 설정을 읽는다.

## 계산 추적 — 호두 깜빠뉴 정가 4,350원, 골드 10%

| 화면 | 코드 | 계산 | 결과 |
|---|---|---|---|
| 상세 | `shop_views.py:17-19` | 4350 × (100 − 10) // 100 = 3915 → 3915 − 3915 % 10(= 5) | 3,910원 |
| 목록 | `templatetags/member.py:16-18` | 위와 같은 식 | 3,910원 |
| 장바구니 | `shop_views.py:70` | 4350 × 0.9 = 3915.0 → `quantize(Decimal("1E1"), ROUND_HALF_UP)`: 10원 자리로 391.5 → 반올림 392 | 단가 3,920원 · 2개 7,840원 |
| 주문 | `shop_views.py:92` | `int(4350 × 0.9)` = 3915 → 3915 // 10 × 10 | 단가 3,910원 · 2개 7,820원 |
| 배너 | `header_extra.html:11` | 글자 「골드 회원 10% 할인」 | 10% |

상세 3,910 · 장바구니 3,920 · 합계 7,840 · 주문 7,820이 모두 나온다. 1단계 측정값(CONTRACT-2 「재현」)과 같다.
- 장바구니 반올림은 버릴 끝자리가 5 이상일 때만 틀린다(3,915 → 3,920). 2,990원은 2,691 → 2,690으로 규칙과 같다(손계산).
- 실행해서 확인한 것은 없다. 위 값은 코드 읽기와 손계산이고 측정값과 일치한다(추측: `4350 * 0.9`가 정확히 3915.0이라는 부동소수 계산).

## 할인율을 15%로 바꾸려면 — 지금 코드에서 고칠 곳

| # | 위치 | 하는 일 | 설정을 따르나 |
|---|---|---|---|
| 1 | `bakery/settings.py:69` | `MEMBER_DISCOUNT_RATES` 값(운영팀이 바꾼다, 제약 3) | 원천 |
| 2 | `catalog/shop_views.py:70` | 장바구니 `0.9` | 아니오 |
| 3 | `catalog/shop_views.py:92` | 주문 `0.9` | 아니오 |
| 4 | `templates/partials/header_extra.html:11` | 배너 「10%」 | 아니오 |

**4곳**(설정 1 + 직접 적은 곳 3)이다. 설정을 따라가는 곳은 상세(`shop_views.py:17`)와 목록(`member.py:16`) 둘뿐이다. 고친 뒤에는 설정 1곳만 바꾸면 된다(제약 1 · 2).

## 고칠 방법 두 가지

| 기준 | A (추천): `templatetags/member.py`에 모으기 | B: 새 파일 `catalog/pricing.py` |
|---|---|---|
| 바꿀 파일 | 3개 — `catalog/shop_views.py` · `catalog/templatetags/member.py` · `templates/partials/header_extra.html` | 4~5개(새 파일 + 위 셋 또는 `context_processors.py`) |
| 설정 읽는 곳 | `member.py` 1곳 | `pricing.py` 1곳 |
| 제약 1 · 2 · 4 | 지킨다 | 지킨다 |
| 단점 | 뷰가 templatetags 모듈을 가져다 쓰는 구조 | 파일이 늘어난다 |

파일이 적은 A를 추천한다. 설정 파일은 제약 3 때문에 바꾸지 않는다.

주의(수정 때 지킨다):
1. 일반 등급(할인율 0)에 10원 버림을 그대로 쓰면 정가 2,995원이 2,990원이 되어 P1이 깨진다. 할인율 0이면 정가를 그대로 돌려준다.
2. 배너의 할인율 칸은 설정값을 읽어 채우고 숫자를 직접 적지 않는다(검사 도구의 하드코딩 규칙은 `10%` · `0.9`를 찾는다).
3. `shop_views.py:3`의 `decimal` import 정리가 따라온다.

## 영향 범위

- `member_price` 필터는 `templates/catalog/product_list.html:2,22`에서만 쓴다.
- `header_extra.html`은 `templates/base.html:57`이 **모든 화면**에 넣는다(공용). 같은 파일의 회원 등급 선택 상자(`header_extra.html:2-10` → `catalog/urls.py:11` `set_tier`)도 영향권이지만 `notes/keep-2.md`에 없다 — 새 기능으로 지켜야 한다.
- 상품 목록 뷰와 템플릿은 문제 1이 고친 것이라 건드리지 않는다. `member.py` 필터만 목록의 모든 행에서 불린다.
- `catalog/context_processors.py:member`(`settings.py:43`)는 모든 화면이 실행하지만 이번에 바꾸지 않는다.
