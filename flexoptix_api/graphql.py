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

from .models import Flexoptix_Api


@strawberry_django.type(
    Flexoptix_Api,
    fields='__all__',
)
class Flexoptix_ApiType:
    """GraphQL type for Flexoptix_Api model."""
    pass


@strawberry.type(name="Query")
class Flexoptix_ApiQuery:
    """GraphQL queries for NetBox flexoptix_api Plugin."""

    flexoptixapi: Flexoptix_ApiType = strawberry_django.field()
    flexoptixapi_list: List[Flexoptix_ApiType] = strawberry_django.field()


schema = [
    Flexoptix_ApiQuery,
]

