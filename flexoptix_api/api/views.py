"""
API viewsets for NetBox flexoptix_api Plugin.

For more information on NetBox REST API viewsets, see:
https://docs.netbox.dev/en/stable/plugins/development/rest-api/#viewsets

For Django REST Framework viewsets, see:
https://www.django-rest-framework.org/api-guide/viewsets/
"""

from netbox.api.viewsets import NetBoxModelViewSet

from ..models import FlexoptixSerial
from .serializers import FlexoptixSerialSerializer


class FlexoptixSerialViewSet(NetBoxModelViewSet):
    queryset = FlexoptixSerial.objects.all()
    serializer_class = FlexoptixSerialSerializer
