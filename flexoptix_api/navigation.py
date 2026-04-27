"""
Navigation menu items for NetBox flexoptix_api Plugin.

For more information on navigation menus, see:
https://docs.netbox.dev/en/stable/plugins/development/navigation/
"""

from netbox.plugins import PluginMenuButton, PluginMenuItem

plugin_buttons = [
    PluginMenuButton(
        link="plugins:flexoptix_api:flexoptixapi_add",
        title="Add",
        icon_class="mdi mdi-plus-thick",
    )
]

menu_items = (
    PluginMenuItem(
        link="plugins:flexoptix_api:dashboard",
        link_text="Flexoptix API",
        buttons=plugin_buttons,
    ),
)
