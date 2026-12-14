"""ID 검사(문제 2): 매핑의 ID 형식 · 중복, 회원가(PRICING) · 상품 목록(CATALOG) 기능의 매핑 ↔ 테스트 주석."""

from django.test import SimpleTestCase

from catalog.tests import ids


class IdChecks(SimpleTestCase):
    def test_ids_format_and_no_duplicates(self):
        problems = ids.check_format_and_duplicates()
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_map_matches_test_comments(self):
        problems = ids.check_map_vs_tests(("CATALOG", "PRICING", "COMMON"))
        self.assertEqual(problems, [], "\n" + "\n".join(problems))
