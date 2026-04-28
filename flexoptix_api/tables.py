"""
Tables for NetBox flexoptix_api Plugin.

For more information on NetBox tables, see:
https://docs.netbox.dev/en/stable/plugins/development/tables/

For django-tables2 documentation, see:
https://django-tables2.readthedocs.io/
"""

import django_tables2 as tables
from netbox.tables import NetBoxTable

from .models import FlexoptixSerial


class FlexoptixSerialTable(NetBoxTable):
    serial = tables.Column(linkify=True)

    class Meta(NetBoxTable.Meta):
        model = FlexoptixSerial
        fields = ("pk", "id", "serial", "fetched_at", "last_error", "actions")
        default_columns = ("serial", "fetched_at")
