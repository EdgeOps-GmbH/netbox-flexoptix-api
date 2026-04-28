"""
NetBox flexoptix_api Plugin

Plugin configuration for NetBox flexoptix_api Plugin.

For a complete list of PluginConfig attributes, see:
https://netboxlabs.com/docs/netbox/plugins/development/#pluginconfig-attributes
"""

__author__ = """Moritz Frenzel"""
__email__ = "hello@edgeops.de"
__version__ = "0.1.0"


from netbox.plugins import PluginConfig


class FlexoptixApiConfig(PluginConfig):
    name = "flexoptix_api"
    verbose_name = "NetBox flexoptix_api Plugin"
    description = "NetBox plugin for flexoptix_api."
    author = "Moritz Frenzel"
    author_email = "hello@edgeops.de"
    version = __version__
    base_url = "flexoptix-api"
    min_version = "4.5.0"
    max_version = "4.5.99"
    release_track = "alpha"

    required_settings = ["api_user", "api_password"]
    default_settings = {
        "api_base": "https://www.flexoptix.net/rest/V1/",
    }

    graphql_schema = "graphql.schema"
    events_pipeline = ["flexoptix_api.events.update_cable_from_flexoptix"]


config = FlexoptixApiConfig
