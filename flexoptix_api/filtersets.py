"""
Filtersets for NetBox flexoptix_api Plugin.

For more information on NetBox filtersets, see:
https://docs.netbox.dev/en/stable/plugins/development/filtersets/

For django-filters documentation, see:
https://django-filter.readthedocs.io/
"""

from netbox.filtersets import NetBoxModelFilterSet

from .models import Flexoptix_Api


class Flexoptix_ApiFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = Flexoptix_Api
        fields = ("id", "name")

    def search(self, queryset, name, value):
        return queryset.filter(name__icontains=value)
