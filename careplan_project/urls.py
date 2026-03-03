from django.contrib import admin
from django.urls import path

from careplan.views import careplan_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", careplan_view, name="careplan_form"),
]

