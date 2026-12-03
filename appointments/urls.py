from django.urls import path

from .views import (
    AppointmentListCreateView,
    AppointmentDetailView,
    DoctorAvailabilityListCreateView,
)

app_name = "appointments"

urlpatterns = [
    path(
        "",
        AppointmentListCreateView.as_view(),
        name="appointment-list-create",
    ),
    path(
        "<int:pk>/",
        AppointmentDetailView.as_view(),
        name="appointment-detail",
    ),
    path(
        "availability/",
        DoctorAvailabilityListCreateView.as_view(),
        name="availability-list-create",
    ),
]
