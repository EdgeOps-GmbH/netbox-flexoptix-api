"""
Forms for NetBox flexoptix_api Plugin.

For more information on NetBox forms, see:
https://docs.netbox.dev/en/stable/plugins/development/forms/
"""

from netbox.forms import NetBoxModelForm

from .models import Flexoptix_Api


class Flexoptix_ApiForm(NetBoxModelForm):
    class Meta:
        model = Flexoptix_Api
        fields = ("name", "tags")
