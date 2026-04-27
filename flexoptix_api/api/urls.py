"""
API URL patterns for NetBox flexoptix_api Plugin.

For more information on NetBox REST API routing, see:
https://docs.netbox.dev/en/stable/plugins/development/rest-api/#routers

For Django REST Framework routers, see:
https://www.django-rest-framework.org/api-guide/routers/
"""

from netbox.api.routers import NetBoxRouter

from .views import FlexoptixSerialViewSet

app_name = "flexoptix_api"

router = NetBoxRouter()
router.register("flexoptix-serials", FlexoptixSerialViewSet)

urlpatterns = router.urls
