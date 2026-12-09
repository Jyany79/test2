from wagtail.api.v2.views import PagesAPIViewSet
from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.images.api.v2.views import ImagesAPIViewSet
from wagtail.documents.api.v2.views import DocumentsAPIViewSet


class LegacyFindRedirectMixin:
    """[Kept legacy behaviour] find/ redirects to the detail URL without query parameters.

    Wagtail 7.1+ keeps the other query parameters (and adds a bare "?" when there are none).
    Before that, the redirect went to the plain detail URL. External clients saw that URL.
    """

    def find_view(self, request):
        response = super().find_view(request)
        response["Location"] = response["Location"].split("?", 1)[0]
        return response


class BakeryPagesAPIViewSet(LegacyFindRedirectMixin, PagesAPIViewSet):
    pass


class BakeryImagesAPIViewSet(LegacyFindRedirectMixin, ImagesAPIViewSet):
    pass


class BakeryDocumentsAPIViewSet(LegacyFindRedirectMixin, DocumentsAPIViewSet):
    pass

# Create the router. "wagtailapi" is the URL namespace
api_router = WagtailAPIRouter('wagtailapi')

# Add the three endpoints using the "register_endpoint" method.
# The first parameter is the name of the endpoint (eg. pages, images). This
# is used in the URL of the endpoint
# The second parameter is the endpoint class that handles the requests
api_router.register_endpoint('pages', BakeryPagesAPIViewSet)
api_router.register_endpoint('images', BakeryImagesAPIViewSet)
api_router.register_endpoint('documents', BakeryDocumentsAPIViewSet)
