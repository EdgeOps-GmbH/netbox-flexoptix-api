"""
URL patterns for NetBox flexoptix_api Plugin.

For more information on URL routing, see:
https://docs.netbox.dev/en/stable/plugins/development/views/#url-registration

For Django URL patterns, see:
https://docs.djangoproject.com/en/stable/topics/http/urls/
"""

from django.urls import path
from netbox.views.generic import ObjectChangeLogView

from . import models, views

urlpatterns = (
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("flexoptix-serials/", views.FlexoptixSerialListView.as_view(), name="flexoptixserial_list"),
    path("flexoptix-serials/add/", views.FlexoptixSerialEditView.as_view(), name="flexoptixserial_add"),
    path("flexoptix-serials/<int:pk>/", views.FlexoptixSerialView.as_view(), name="flexoptixserial"),
    path("flexoptix-serials/<int:pk>/edit/", views.FlexoptixSerialEditView.as_view(), name="flexoptixserial_edit"),
    path(
        "flexoptix-serials/<int:pk>/delete/", views.FlexoptixSerialDeleteView.as_view(), name="flexoptixserial_delete"
    ),
    path(
        "flexoptix-serials/<int:pk>/refresh/",
        views.FlexoptixSerialRefreshView.as_view(),
        name="flexoptixserial_refresh",
    ),
    path(
        "flexoptix-serials/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="flexoptixserial_changelog",
        kwargs={"model": models.FlexoptixSerial},
    ),
)
