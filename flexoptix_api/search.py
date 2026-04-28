"""
Search indexes for NetBox flexoptix_api Plugin.

This module defines search indexes to make plugin models searchable in NetBox's
global search. See: https://docs.netbox.dev/en/stable/plugins/development/search/
"""

from netbox.search import SearchIndex

from .models import FlexoptixSerial


class FlexoptixSerialIndex(SearchIndex):
    """Search index for FlexoptixSerial model."""

    model = FlexoptixSerial

    fields = (
        ("serial", 100),
    )

    display_attrs = (
        "fetched_at",
    )


indexes = (
    FlexoptixSerialIndex,
)
