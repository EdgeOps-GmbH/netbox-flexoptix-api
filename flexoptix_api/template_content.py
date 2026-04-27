import html

import requests
from django.conf import settings
from netbox.plugins import PluginTemplateExtension

TEMPLATE = "flexoptix_api/inc/cable_serial_info.html"


def _render_flexoptix_info(extension, serial_number):
    if not serial_number:
        return ""

    config = settings.PLUGINS_CONFIG.get("flexoptix_api", {})
    api_base = config.get("api_base", "").rstrip("/")
    api_user = config.get("api_user", "")
    api_password = config.get("api_password", "")

    if not api_base or not api_user or not api_password:
        return extension.render(
            TEMPLATE,
            extra_context={"error": "Flexoptix API plugin not configured."},
        )

    try:
        token_resp = requests.post(
            f"{api_base}/integration/customer/token",
            json={"username": api_user, "password": api_password},
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            timeout=10,
        )
        token_resp.raise_for_status()
        token = token_resp.json()

        serial_resp = requests.get(
            f"{api_base}/flexoptix/serial-number/{serial_number}",
            headers={"Accept": "application/json", "Authorization": f"Bearer {token}"},
            timeout=10,
        )
        serial_resp.raise_for_status()
        data = serial_resp.json()

        if isinstance(data, list):
            item = data[0] if data else None
        else:
            item = data

        if not item:
            return extension.render(
                TEMPLATE,
                extra_context={"error": f"Serial number '{serial_number}' not found in Flexoptix."},
            )

        if item.get("product", {}).get("name"):
            item["product"]["name"] = html.unescape(item["product"]["name"])

        return extension.render(TEMPLATE, extra_context={"item": item})

    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        if status == 401:
            error = "Flexoptix API authentication failed."
        elif status == 404:
            error = f"Serial number '{serial_number}' not found in Flexoptix."
        else:
            error = f"Flexoptix API returned HTTP {status}."
    except requests.exceptions.ConnectionError:
        error = "Could not connect to Flexoptix API."
    except requests.exceptions.Timeout:
        error = "Flexoptix API request timed out."
    except (requests.exceptions.RequestException, KeyError, IndexError) as exc:
        error = f"Flexoptix API error: {exc}"

    return extension.render(TEMPLATE, extra_context={"error": error})


class CableFlexoptixInfo(PluginTemplateExtension):
    models = ["dcim.cable"]

    def right_page(self):
        cable = self.context["object"]
        return _render_flexoptix_info(self, cable.label)


class ModuleFlexoptixInfo(PluginTemplateExtension):
    models = ["dcim.module"]

    def right_page(self):
        module = self.context["object"]
        return _render_flexoptix_info(self, module.serial)


template_extensions = [CableFlexoptixInfo, ModuleFlexoptixInfo]
