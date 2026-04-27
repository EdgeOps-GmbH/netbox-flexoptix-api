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
    path("flexoptix-apis/", views.Flexoptix_ApiListView.as_view(), name="flexoptixapi_list"),
    path("flexoptix-apis/add/", views.Flexoptix_ApiEditView.as_view(), name="flexoptixapi_add"),
    path("flexoptix-apis/<int:pk>/", views.Flexoptix_ApiView.as_view(), name="flexoptixapi"),
    path("flexoptix-apis/<int:pk>/edit/", views.Flexoptix_ApiEditView.as_view(), name="flexoptixapi_edit"),
    path("flexoptix-apis/<int:pk>/delete/", views.Flexoptix_ApiDeleteView.as_view(), name="flexoptixapi_delete"),
    path(
        "flexoptix-apis/<int:pk>/changelog/",
        ObjectChangeLogView.as_view(),
        name="flexoptixapi_changelog",
        kwargs={"model": models.Flexoptix_Api},
    ),
)
