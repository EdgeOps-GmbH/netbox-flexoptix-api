"""
API viewsets for NetBox flexoptix_api Plugin.

For more information on NetBox REST API viewsets, see:
https://docs.netbox.dev/en/stable/plugins/development/rest-api/#viewsets

For Django REST Framework viewsets, see:
https://www.django-rest-framework.org/api-guide/viewsets/
"""

from netbox.api.viewsets import NetBoxModelViewSet

from ..models import Flexoptix_Api
from .serializers import Flexoptix_ApiSerializer


class Flexoptix_ApiViewSet(NetBoxModelViewSet):
    queryset = Flexoptix_Api.objects.all()
    serializer_class = Flexoptix_ApiSerializer

