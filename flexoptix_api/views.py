"""
Views for NetBox flexoptix_api Plugin.

For more information on NetBox views, see:
https://docs.netbox.dev/en/stable/plugins/development/views/

For generic view classes, see:
https://docs.netbox.dev/en/stable/development/views/
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from netbox.plugins import get_plugin_config
from netbox.views import generic

from . import filtersets, forms, models, tables
from .client import (
    FlexoptixAuthError,
    FlexoptixConfigError,
    FlexoptixConnectionError,
    FlexoptixError,
    authenticate,
    get_serial,
)


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Restrict access to staff users."""

    def test_func(self):
        return self.request.user.is_staff


class DashboardView(StaffRequiredMixin, View):
    template_name = "flexoptix_api/dashboard.html"

    def get(self, request):
        api_base = (get_plugin_config("flexoptix_api", "api_base") or "").rstrip("/")
        api_user = get_plugin_config("flexoptix_api", "api_user") or ""

        context = {
            "api_user": api_user,
            "api_base": api_base,
            "error": None,
            "authenticated": False,
        }

        try:
            authenticate()
            context["authenticated"] = True
        except FlexoptixConfigError as exc:
            context["error"] = str(exc)
        except FlexoptixAuthError:
            context["error"] = "Authentication failed: invalid credentials."
        except FlexoptixConnectionError as exc:
            context["error"] = f"Could not reach Flexoptix API: {exc}"
        except FlexoptixError as exc:
            context["error"] = f"Flexoptix API error: {exc}"

        return render(request, self.template_name, context)


class FlexoptixSerialView(generic.ObjectView):
    queryset = models.FlexoptixSerial.objects.all()


class FlexoptixSerialListView(generic.ObjectListView):
    queryset = models.FlexoptixSerial.objects.all()
    table = tables.FlexoptixSerialTable
    filterset = filtersets.FlexoptixSerialFilterSet


class FlexoptixSerialEditView(generic.ObjectEditView):
    queryset = models.FlexoptixSerial.objects.all()
    form = forms.FlexoptixSerialForm


class FlexoptixSerialDeleteView(generic.ObjectDeleteView):
    queryset = models.FlexoptixSerial.objects.all()


class FlexoptixSerialRefreshView(StaffRequiredMixin, View):
    """POST-only action: re-fetch payload from Flexoptix for a single serial."""

    def post(self, request, pk):
        obj = get_object_or_404(models.FlexoptixSerial, pk=pk)
        try:
            get_serial(obj.serial, force_refresh=True)
            messages.success(request, f"Refreshed {obj.serial}.")
        except FlexoptixError as exc:
            messages.error(request, f"Refresh failed: {exc}")
        return redirect(obj.get_absolute_url())
