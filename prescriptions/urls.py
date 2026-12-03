from django.urls import path

from .views import (
    PrescriptionListCreateView,
    PrescriptionDetailView,
    PrescriptionCancelView,
)

app_name = "prescriptions"

urlpatterns = [
    path(
        "",
        PrescriptionListCreateView.as_view(),
        name="prescription-list-create",
    ),

    path(
        "<int:pk>/",
        PrescriptionDetailView.as_view(),
        name="prescription-detail",
    ),

    path(
        "<int:pk>/cancel/",
        PrescriptionCancelView.as_view(),
        name="prescription-cancel",
    ),
]