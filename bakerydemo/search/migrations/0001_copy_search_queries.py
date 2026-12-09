"""Copy the search query history (Query, QueryDailyHits) from wagtailsearch to wagtailsearchpromotions.

Wagtail 5.0 moved these models to wagtail.contrib.search_promotions and copied the rows in
wagtailsearchpromotions 0004_copy_queries. Wagtail 6.0 turned that migration into a no-op and
wagtailsearch 0008 drops the old tables, so a database coming straight from Wagtail 2.16 would
lose its search history. This migration does the copy (same ids) before both of those run.
On a new database the old tables are empty and nothing is copied.
"""
from django.db import migrations


def copy_queries(apps, schema_editor):
    OldQuery = apps.get_model("wagtailsearch", "Query")
    OldDailyHits = apps.get_model("wagtailsearch", "QueryDailyHits")
    NewQuery = apps.get_model("wagtailsearchpromotions", "Query")
    NewDailyHits = apps.get_model("wagtailsearchpromotions", "QueryDailyHits")

    if NewQuery.objects.exists():
        # Already copied (the database went through Wagtail 5.x).
        return

    NewQuery.objects.bulk_create(
        NewQuery(id=query.id, query_string=query.query_string)
        for query in OldQuery.objects.order_by("id")
    )
    NewDailyHits.objects.bulk_create(
        NewDailyHits(id=hit.id, query_id=hit.query_id, date=hit.date, hits=hit.hits)
        for hit in OldDailyHits.objects.order_by("id")
    )


class Migration(migrations.Migration):

    dependencies = [
        ("wagtailsearch", "0007_delete_editorspick"),
        ("wagtailsearchpromotions", "0003_query_querydailyhits"),
    ]

    run_before = [
        ("wagtailsearchpromotions", "0005_switch_query_model"),
        ("wagtailsearch", "0008_remove_query_and_querydailyhits_models"),
    ]

    operations = [
        migrations.RunPython(copy_queries, migrations.RunPython.noop),
    ]
