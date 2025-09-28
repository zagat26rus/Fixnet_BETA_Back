import requests
from django.conf import settings
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import (
    ServiceCenter, RepairRequest, SupportMessage,
    Brand, DeviceModel, RepairIssue, DeviceModelPrice
)
from .serializers import (
    ServiceCenterSerializer, RepairRequestSerializer, SupportMessageSerializer,
    BrandSerializer, DeviceModelSerializer, RepairIssueSerializer, DeviceModelPriceSerializer
)


# --------- Telegram ---------
def send_tg_message(chat_id: str, text: str, token: str | None):
    token = token or ""
    if not token or not chat_id:
        return
    try:
        requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"},
            timeout=7,
        )
    except requests.RequestException:
        pass
# ----------------------------


class BrandViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Brand.objects.all().order_by("name")
    serializer_class = BrandSerializer
    permission_classes = [permissions.AllowAny]


class DeviceModelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DeviceModel.objects.select_related("brand").all().order_by("brand__name", "name")
    serializer_class = DeviceModelSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = super().get_queryset()
        brand_id = self.request.query_params.get("brand")
        q = self.request.query_params.get("q")
        if brand_id:
            qs = qs.filter(brand_id=brand_id)
        if q:
            qs = qs.filter(name__icontains=q)
        return qs


class RepairIssueViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RepairIssue.objects.all().order_by("name")
    serializer_class = RepairIssueSerializer
    permission_classes = [permissions.AllowAny]


class DeviceModelPriceViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Возвращает цены для конкретной модели.
    /api/model-prices/?model=<id>
    """
    queryset = DeviceModelPrice.objects.select_related("device_model", "issue").all()
    serializer_class = DeviceModelPriceSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None  
def get_queryset(self):
    qs = super().get_queryset()
    model_id = self.request.query_params.get("model")
    try:
        mid = int(model_id) if model_id is not None else None
    except (TypeError, ValueError):
        # неверный параметр — просто пустой список вместо 500-ой
        return qs.none()
    if mid:
        qs = qs.filter(device_model_id=mid)
    return qs.order_by("issue__name")


class ServiceCenterViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ServiceCenter.objects.all().order_by("name")
    serializer_class = ServiceCenterSerializer
    permission_classes = [permissions.AllowAny]


class RepairRequestViewSet(viewsets.ModelViewSet):
    queryset = RepairRequest.objects.all()
    serializer_class = RepairRequestSerializer
    http_method_names = ["get", "post", "head", "options"]
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        obj: RepairRequest = ser.save()

        chat_id = obj.center.telegram_chat_id.strip() if obj.center and obj.center.telegram_chat_id else ""
        token = obj.center.telegram_bot_token.strip() if obj.center and obj.center.telegram_bot_token else ""
        if not chat_id:
            chat_id = (getattr(settings, "TELEGRAM_DEFAULT_ADMIN_CHAT_ID", "") or "").strip()
        if not token:
            token = (getattr(settings, "TELEGRAM_BOT_TOKEN", "") or "").strip()

        msg = (
            "<b>Новая заявка FixNet</b>\n"
            f"Сервис: {obj.center or '—'}\n"
            f"Устройство: {obj.brand} {obj.model}\n"
            f"Неисправность: {obj.issue}\n"
            f"Клиент: {obj.customer_name}\n"
            f"Телефон: {obj.customer_phone}\n"
            f"Статус: {obj.status}\n"
        )
        send_tg_message(chat_id, msg, token)

        headers = self.get_success_headers(ser.data)
        return Response(ser.data, status=status.HTTP_201_CREATED, headers=headers)


class SupportMessageViewSet(viewsets.ModelViewSet):
    queryset = SupportMessage.objects.select_related("repair_request").all()
    serializer_class = SupportMessageSerializer
    http_method_names = ["get", "post", "head", "options"]
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = super().get_queryset()
        rid = self.request.query_params.get("repair_request")
        if rid:
            qs = qs.filter(repair_request_id=rid)
        return qs


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def devices_catalog(request):
    """Старый запасной каталог (можно удалить при ненадобности)."""
    catalog = {
        "iPhone": {"13 серия": ["13", "13 Mini", "13 Pro", "13 Pro Max"]},
        "Samsung": {"S": ["S21", "S22", "S23"]},
        "Xiaomi": {"Mi": ["Mi 11"]},
    }
    return Response(catalog)
