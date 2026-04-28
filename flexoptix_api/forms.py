"""
Forms for NetBox flexoptix_api Plugin.

For more information on NetBox forms, see:
https://docs.netbox.dev/en/stable/plugins/development/forms/
"""

from netbox.forms import NetBoxModelForm

from .models import FlexoptixSerial


class FlexoptixSerialForm(NetBoxModelForm):
    class Meta:
        model = FlexoptixSerial
        fields = ("serial", "tags")
