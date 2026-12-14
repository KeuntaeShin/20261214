from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = (
        "2022 판(Wagtail 2.16) DB를 현행 판으로 올린다. `migrate`와 같되, 그 앞에 한 가지를 한다: "
        "Wagtail 4.0이 PageRevision 모델을 Revision으로 바꿀 때 권한 이름도 바뀌는데, 그 이름이 "
        "이미 만들어져 있으면 Django가 'permission rename conflict'로 멈춘다. "
        "migrate 전에 옛 권한 이름을 새 이름으로 미리 바꿔 두면 충돌하지 않는다. migrate 뒤에는 검색 색인을 다시 만든다. 몇 번을 돌려도 같은 결과다."
    )

    def handle(self, *args, **options):
        tables = connection.introspection.table_names()
        if "wagtailcore_pagerevision" in tables and "auth_permission" in tables:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE auth_permission "
                    "SET codename = REPLACE(codename, 'pagerevision', 'revision'), "
                    "name = REPLACE(name, 'page revision', 'revision') "
                    "WHERE codename LIKE '%\\_pagerevision' ESCAPE '\\' "
                    "AND content_type_id IN (SELECT id FROM django_content_type "
                    "WHERE app_label = 'wagtailcore' AND model = 'pagerevision')"
                )
                self.stdout.write(f"권한 이름 정리: {cursor.rowcount}건")
        call_command("migrate", verbosity=options.get("verbosity", 1))
        # 검색 색인의 구조가 바뀌었다(wagtailsearch 0008~0010). 옛 색인은 버리고 다시 만든다.
        call_command("update_index", verbosity=options.get("verbosity", 1))
