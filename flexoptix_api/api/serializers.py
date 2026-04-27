"""
API serializers for NetBox flexoptix_api Plugin.

Serializers are required for NetBox event handling (webhooks, change logging).
They also power the REST API endpoints.

For more information on NetBox REST API serializers, see:
https://docs.netbox.dev/en/stable/plugins/development/rest-api/#serializers

For Django REST Framework serializers, see:
https://www.django-rest-framework.org/api-guide/serializers/
"""

from netbox.api.serializers import NetBoxModelSerializer
from rest_framework import serializers

from ..models import Flexoptix_Api


class Flexoptix_ApiSerializer(NetBoxModelSerializer):
    url = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:flexoptix_api-api:flexoptixapi-detail"
    )

    class Meta:
        model = Flexoptix_Api
        fields = ("id", "url", "display", "name", "tags", "custom_fields", "created", "last_updated")
