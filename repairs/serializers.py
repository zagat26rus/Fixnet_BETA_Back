from rest_framework import serializers
from .models import (
    ServiceCenter, RepairRequest, SupportMessage,
    Brand, DeviceModel, RepairIssue, DeviceModelPrice
)


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ("id", "name")


class DeviceModelSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    brand_id = serializers.PrimaryKeyRelatedField(
        source="brand", queryset=Brand.objects.all(), write_only=True
    )

    class Meta:
        model = DeviceModel
        fields = ("id", "name", "brand", "brand_id")


class RepairIssueSerializer(serializers.ModelSerializer):
    class Meta:
        model = RepairIssue
        fields = ("id", "code", "name")


class DeviceModelPriceSerializer(serializers.ModelSerializer):
    issue = RepairIssueSerializer(read_only=True)
    issue_id = serializers.PrimaryKeyRelatedField(
        source="issue", queryset=RepairIssue.objects.all(), write_only=True
    )

    class Meta:
        model = DeviceModelPrice
        fields = ("id", "issue", "issue_id", "price_min", "price_max", "hours")


class ServiceCenterSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCenter
        fields = "__all__"


class RepairRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = RepairRequest
        fields = "__all__"
        read_only_fields = ("status", "created_at")

    def validate(self, attrs):
        if not attrs.get("agree_to_offer"):
            raise serializers.ValidationError({"agree_to_offer": "Необходимо согласиться с офертой."})
        phone = (attrs.get("customer_phone") or "").replace(" ", "")
        if len(phone) < 7:
            raise serializers.ValidationError({"customer_phone": "Укажите корректный номер телефона."})
        return attrs

    def create(self, validated_data):
        validated_data["status"] = "created"
        return super().create(validated_data)


class SupportMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportMessage
        fields = "__all__"
        read_only_fields = ("created_at",)
