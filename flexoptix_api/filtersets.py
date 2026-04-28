"""
Filtersets for NetBox flexoptix_api Plugin.

For more information on NetBox filtersets, see:
https://docs.netbox.dev/en/stable/plugins/development/filtersets/

For django-filters documentation, see:
https://django-filter.readthedocs.io/
"""

from netbox.filtersets import NetBoxModelFilterSet

from .models import FlexoptixSerial


class FlexoptixSerialFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = FlexoptixSerial
        fields = ("id", "serial")

    def search(self, queryset, name, value):
        return queryset.filter(serial__icontains=value)
