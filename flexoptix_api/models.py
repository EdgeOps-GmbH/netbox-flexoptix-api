"""
Models for NetBox flexoptix_api Plugin.

For more information on NetBox models, see:
https://docs.netbox.dev/en/stable/plugins/development/models/

For NetBox model features (tags, custom fields, change logging, etc.), see:
https://docs.netbox.dev/en/stable/development/models/#netbox-model-features
"""

from django.db import models
from django.urls import reverse
from netbox.models import NetBoxModel


class FlexoptixSerial(NetBoxModel):
    """
    Persistent cache of payloads fetched from the Flexoptix API for a given
    serial number. Flexoptix data is effectively immutable per serial, so
    cache invalidation is explicit (refresh action / management command),
    not TTL-based.
    """

    serial = models.CharField(max_length=128, unique=True)
    payload = models.JSONField(blank=True, default=dict)
    fetched_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="")

    class Meta:
        app_label = "flexoptix_api"
        ordering = ("serial",)
        verbose_name = "Flexoptix Serial"
        verbose_name_plural = "Flexoptix Serials"

    def __str__(self):
        return self.serial

    def get_absolute_url(self):
        return reverse("plugins:flexoptix_api:flexoptixserial", args=[self.pk])
