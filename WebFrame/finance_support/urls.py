from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "finance_support"
urlpatterns = [
    path("", RedirectView.as_view(pattern_name="login"), name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("cases/new/", views.case_create, name="case_create"),
    path("support/new/", views.customer_case_create, name="customer_case_create"),
    path("cases/<int:case_id>/", views.case_detail, name="case_detail"),
    path("cases/<int:case_id>/edit/", views.case_edit, name="case_edit"),
    path("cases/<int:case_id>/delete/", views.case_delete, name="case_delete"),
    path("customers/", views.customer_list, name="customers"),
    path("customers/new/", views.customer_create, name="customer_create"),
]
