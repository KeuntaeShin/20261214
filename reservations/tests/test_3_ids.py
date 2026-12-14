"""ID 검사(문제 3): 픽업 예약(PICKUP) 기능의 매핑 ↔ 테스트 주석. 공통 로직은 catalog/tests/ids.py."""

from django.test import SimpleTestCase

from catalog.tests import ids


class IdChecks(SimpleTestCase):
    def test_ids_format_and_no_duplicates(self):
        problems = ids.check_format_and_duplicates()
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_map_matches_test_comments(self):
        problems = ids.check_map_vs_tests(("PICKUP",))
        self.assertEqual(problems, [], "\n" + "\n".join(problems))
