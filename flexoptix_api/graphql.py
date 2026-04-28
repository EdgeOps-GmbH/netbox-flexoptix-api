"""
GraphQL schema for NetBox flexoptix_api Plugin.

For more information on NetBox GraphQL, see:
https://docs.netbox.dev/en/stable/plugins/development/graphql/

For Strawberry GraphQL documentation, see:
https://strawberry.rocks/
"""

from typing import List

import strawberry
import strawberry_django

from .models import FlexoptixSerial


@strawberry_django.type(
    FlexoptixSerial,
    fields='__all__',
)
class FlexoptixSerialType:
    """GraphQL type for FlexoptixSerial model."""
    pass


@strawberry.type(name="Query")
class FlexoptixSerialQuery:
    """GraphQL queries for NetBox flexoptix_api Plugin."""

    flexoptixserial: FlexoptixSerialType = strawberry_django.field()
    flexoptixserial_list: List[FlexoptixSerialType] = strawberry_django.field()


schema = [
    FlexoptixSerialQuery,
]
