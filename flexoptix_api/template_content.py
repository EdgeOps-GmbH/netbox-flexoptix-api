from netbox.plugins import PluginTemplateExtension

from .client import (
    FlexoptixAuthError,
    FlexoptixConfigError,
    FlexoptixConnectionError,
    FlexoptixError,
    FlexoptixNotFound,
    get_serial,
)

TEMPLATE = "flexoptix_api/inc/cable_serial_info.html"
CF_NAME = "flexoptix_serial"


def _serial_from_cf(obj):
    return (obj.custom_field_data or {}).get(CF_NAME)


def _render_flexoptix_info(extension, serial):
    if not serial:
        return ""

    try:
        item = get_serial(serial)
    except FlexoptixConfigError:
        return extension.render(
            TEMPLATE,
            extra_context={"error": "Flexoptix API plugin not configured."},
        )
    except FlexoptixAuthError:
        return extension.render(
            TEMPLATE,
            extra_context={"error": "Flexoptix API authentication failed."},
        )
    except FlexoptixNotFound:
        return extension.render(
            TEMPLATE,
            extra_context={"error": f"Serial number '{serial}' not found in Flexoptix."},
        )
    except FlexoptixConnectionError as exc:
        return extension.render(
            TEMPLATE,
            extra_context={"error": f"Could not reach Flexoptix API: {exc}"},
        )
    except FlexoptixError as exc:
        return extension.render(
            TEMPLATE,
            extra_context={"error": f"Flexoptix API error: {exc}"},
        )

    return extension.render(TEMPLATE, extra_context={"item": item, "serial": serial})


class CableFlexoptixInfo(PluginTemplateExtension):
    models = ["dcim.cable"]

    def right_page(self):
        cable = self.context["object"]
        return _render_flexoptix_info(self, _serial_from_cf(cable))


class ModuleFlexoptixInfo(PluginTemplateExtension):
    models = ["dcim.module"]

    def right_page(self):
        module = self.context["object"]
        return _render_flexoptix_info(self, _serial_from_cf(module))


template_extensions = [CableFlexoptixInfo, ModuleFlexoptixInfo]
