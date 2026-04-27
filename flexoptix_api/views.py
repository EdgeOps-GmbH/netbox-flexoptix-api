"""
Views for NetBox flexoptix_api Plugin.

For more information on NetBox views, see:
https://docs.netbox.dev/en/stable/plugins/development/views/

For generic view classes, see:
https://docs.netbox.dev/en/stable/development/views/
"""

import requests
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views import View
from netbox.views import generic

from . import filtersets, forms, models, tables


class DashboardView(LoginRequiredMixin, View):
    template_name = "flexoptix_api/dashboard.html"

    def get(self, request):
        config = settings.PLUGINS_CONFIG.get("flexoptix_api", {})
        api_base = config.get("api_base", "").rstrip("/")
        api_user = config.get("api_user", "")
        api_password = config.get("api_password", "")

        context = {
            "api_user": api_user,
            "api_base": api_base,
            "token_display": None,
            "error": None,
            "authenticated": False,
        }

        if not api_base or not api_user or not api_password:
            context["error"] = (
                "Plugin configuration incomplete. "
                "Ensure api_base, api_user, and api_password are set in PLUGINS_CONFIG."
            )
            return render(request, self.template_name, context)

        token_url = f"{api_base}/integration/customer/token"
        try:
            response = requests.post(
                token_url,
                json={"username": api_user, "password": api_password},
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                timeout=10,
            )
            response.raise_for_status()
            token = response.json()

            if isinstance(token, str) and token:
                context["authenticated"] = True
                if len(token) <= 16:
                    context["token_display"] = token[:4] + "..." + token[-4:]
                else:
                    context["token_display"] = token[:8] + "..." + token[-4:]
            else:
                context["error"] = "Unexpected response format from Flexoptix API."

        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code if exc.response is not None else "unknown"
            if status_code == 401:
                context["error"] = "Authentication failed: invalid credentials."
            else:
                context["error"] = f"Flexoptix API returned HTTP {status_code}."
        except requests.exceptions.ConnectionError:
            context["error"] = f"Could not connect to Flexoptix API at {token_url}."
        except requests.exceptions.Timeout:
            context["error"] = "Request to Flexoptix API timed out."
        except requests.exceptions.RequestException as exc:
            context["error"] = f"Flexoptix API request failed: {exc}"

        return render(request, self.template_name, context)


class Flexoptix_ApiView(generic.ObjectView):
    queryset = models.Flexoptix_Api.objects.all()


class Flexoptix_ApiListView(generic.ObjectListView):
    queryset = models.Flexoptix_Api.objects.all()
    table = tables.Flexoptix_ApiTable
    filterset = filtersets.Flexoptix_ApiFilterSet


class Flexoptix_ApiEditView(generic.ObjectEditView):
    queryset = models.Flexoptix_Api.objects.all()
    form = forms.Flexoptix_ApiForm


class Flexoptix_ApiDeleteView(generic.ObjectDeleteView):
    queryset = models.Flexoptix_Api.objects.all()
