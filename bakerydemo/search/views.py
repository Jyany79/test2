from django.conf import settings
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.shortcuts import render

from wagtail.models import Page
from wagtail.contrib.search_promotions.models import Query
from wagtail.search.backends import get_search_backend
from wagtail.search.index import get_indexed_models

from bakerydemo.blog.models import BlogPage
from bakerydemo.breads.models import BreadPage
from bakerydemo.locations.models import LocationPage


def legacy_non_page_match_ids(search_query):
    """[Kept legacy behaviour] Ids of non-page indexed objects (images, documents, people) that match.

    The Wagtail 2.16 SQLite database backend searched the full-text index entries of every
    indexed model at once and then filtered the page queryset by the matched object ids.
    A non-page object whose id equals a page id therefore pulled that page into the results
    (e.g. image 39 "Rye Bread" made bread page 39 "Bagel" a result for "bread").
    Wagtail 8 searches each model separately, so this reproduces the old results on purpose.
    """
    backend = get_search_backend()
    ids = set()
    for model in get_indexed_models():
        if issubclass(model, Page) or model._meta.parents:
            continue
        ids.update(obj.pk for obj in backend.search(search_query, model))
    return ids


def search(request):
    # Search
    search_query = request.GET.get('q', None)
    if search_query:
        if 'elasticsearch' in settings.WAGTAILSEARCH_BACKENDS['default']['BACKEND']:
            # In production, use ElasticSearch and a simplified search query, per
            # https://docs.wagtail.org/en/stable/topics/search/backends.html
            # like this:
            search_results = Page.objects.live().search(search_query)
        else:
            # If we aren't using ElasticSearch for the demo, fall back to native db search.
            # But native DB search can't search specific fields in our models on a `Page` query.
            # So for demo purposes ONLY, we hard-code in the model names we want to search.
            blog_results = BlogPage.objects.live().search(search_query)
            blog_page_ids = [p.page_ptr.id for p in blog_results]

            bread_results = BreadPage.objects.live().search(search_query)
            bread_page_ids = [p.page_ptr.id for p in bread_results]

            location_results = LocationPage.objects.live().search(search_query)
            location_result_ids = [p.page_ptr.id for p in location_results]

            page_ids = blog_page_ids + bread_page_ids + location_result_ids

            # [Kept legacy behaviour] see legacy_non_page_match_ids()
            other_ids = legacy_non_page_match_ids(search_query)
            for model in (BlogPage, BreadPage, LocationPage):
                page_ids += list(model.objects.live().filter(id__in=other_ids).values_list('id', flat=True))

            search_results = Page.objects.live().filter(id__in=page_ids)

        query = Query.get(search_query)

        # Record hit
        query.add_hit()

    else:
        search_results = Page.objects.none()

    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(search_results, 10)
    try:
        search_results = paginator.page(page)
    except PageNotAnInteger:
        search_results = paginator.page(1)
    except EmptyPage:
        search_results = paginator.page(paginator.num_pages)

    return render(request, 'search/search_results.html', {
        'search_query': search_query,
        'search_results': search_results,
    })
