from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from rest_framework.routers import DefaultRouter

from repairs.views import (
    ServiceCenterViewSet,
    RepairRequestViewSet,
    SupportMessageViewSet,
    BrandViewSet,
    DeviceModelViewSet,
    RepairIssueViewSet,
    DeviceModelPriceViewSet,
    devices_catalog,
)

router = DefaultRouter()
router.register(r"servicecenters", ServiceCenterViewSet, basename="servicecenter")
router.register(r"repair-requests", RepairRequestViewSet, basename="repairrequest")
router.register(r"support-messages", SupportMessageViewSet, basename="supportmessage")
router.register(r"brands", BrandViewSet, basename="brand")
router.register(r"device-models", DeviceModelViewSet, basename="devicemodel")
router.register(r"issues", RepairIssueViewSet, basename="issue")
router.register(r"model-prices", DeviceModelPriceViewSet, basename="modelprice")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/devices/", devices_catalog),
]

urlpatterns += [
    re_path(r"^$", TemplateView.as_view(template_name="index.html")),
    re_path(r"^(?!api/|admin/).*$", TemplateView.as_view(template_name="index.html")),
]
