from django.contrib import admin
from .models import (
    ServiceCenter, RepairRequest, SupportMessage,
    Brand, DeviceModel, RepairIssue, DeviceModelPrice
)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    search_fields = ("name",)
    list_display = ("name",)


class DeviceModelPriceInline(admin.TabularInline):
    model = DeviceModelPrice
    extra = 0
    autocomplete_fields = ("issue",)
    fields = ("issue", "price_min", "price_max", "hours")


@admin.register(DeviceModel)
class DeviceModelAdmin(admin.ModelAdmin):
    list_display = ("name", "brand")
    list_filter = ("brand",)
    search_fields = ("name", "brand__name")
    inlines = [DeviceModelPriceInline]


@admin.register(RepairIssue)
class RepairIssueAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(DeviceModelPrice)
class DeviceModelPriceAdmin(admin.ModelAdmin):
    list_display = ("device_model", "issue", "price_min", "price_max", "hours")
    list_filter = ("device_model__brand", "issue")
    search_fields = ("device_model__name", "device_model__brand__name", "issue__name")


@admin.register(ServiceCenter)
class ServiceCenterAdmin(admin.ModelAdmin):
    list_display = ("name", "city_display", "phone", "telegram_chat_id", "has_bot_token")
    search_fields = ("name", "address", "phone")
    list_per_page = 50
    fields = (
        "name", "address", "lat", "lng", "hours", "phone",
        "telegram_chat_id", "telegram_bot_token",
    )

    @admin.display(description="Город")
    def city_display(self, obj):
        return (obj.address or "").split(",")[0] if obj.address else ""

    @admin.display(boolean=True, description="Есть бот-токен")
    def has_bot_token(self, obj):
        return bool(obj.telegram_bot_token)


@admin.register(RepairRequest)
class RepairRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "brand", "model", "status", "center", "customer_name", "customer_phone", "created_at")
    list_filter = ("status", "brand")
    search_fields = ("brand", "model", "issue", "customer_name", "customer_phone")
    readonly_fields = ("created_at",)


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "repair_request", "created_at")
    readonly_fields = ("created_at",)
