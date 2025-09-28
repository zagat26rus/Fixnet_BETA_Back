from django.db import models


# ---------- СПРАВОЧНИКИ ----------
class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Бренд"
        verbose_name_plural = "Бренды"
        ordering = ["name"]

    def __str__(self):
        return self.name


class DeviceModel(models.Model):
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name="models")
    name = models.CharField(max_length=120)

    class Meta:
        verbose_name = "Модель устройства"
        verbose_name_plural = "Модели устройств"
        ordering = ["brand__name", "name"]
        unique_together = ("brand", "name")

    def __str__(self):
        return f"{self.brand} {self.name}"


class RepairIssue(models.Model):
    """
    Тип неисправности (экран, батарея и т.д.).
    Используется для ценообразования по моделям.
    """
    code = models.SlugField(max_length=50, unique=True)  # например: screen, battery
    name = models.CharField(max_length=120)             # человекочитаемое имя

    class Meta:
        verbose_name = "Тип неисправности"
        verbose_name_plural = "Типы неисправностей"
        ordering = ["name"]

    def __str__(self):
        return self.name


class DeviceModelPrice(models.Model):
    """
    Цена/время работы для конкретной модели и конкретной неисправности.
    """
    device_model = models.ForeignKey(DeviceModel, on_delete=models.CASCADE, related_name="prices")
    issue = models.ForeignKey(RepairIssue, on_delete=models.CASCADE, related_name="prices")
    price_min = models.DecimalField(max_digits=10, decimal_places=2)
    price_max = models.DecimalField(max_digits=10, decimal_places=2)
    hours = models.DecimalField(max_digits=5, decimal_places=2, help_text="Оценка длительности, часы")

    class Meta:
        verbose_name = "Цена для модели"
        verbose_name_plural = "Цены для моделей"
        unique_together = ("device_model", "issue")
        ordering = ["device_model__brand__name", "device_model__name", "issue__name"]

    def __str__(self):
        return f"{self.device_model} — {self.issue} ({self.price_min}..{self.price_max})"


# ---------- ОСНОВНЫЕ МОДЕЛИ ----------
class ServiceCenter(models.Model):
    name = models.CharField(max_length=200)
    address = models.CharField(max_length=255)
    lat = models.FloatField()
    lng = models.FloatField()
    hours = models.CharField(max_length=100, default="10:00–20:00")
    phone = models.CharField(max_length=50, blank=True)

    telegram_chat_id = models.CharField(
        max_length=64, blank=True, default="",
        help_text="ID чата/группы, куда слать заявки для этого сервиса"
    )
    telegram_bot_token = models.CharField(
        max_length=128, blank=True, default="",
        help_text="Токен бота, который будет слать заявки (можно оставить пустым — возьмётся из .env)"
    )

    class Meta:
        verbose_name = "Сервисный центр"
        verbose_name_plural = "Сервисные центры"

    def __str__(self):
        return self.name


STATUS_CHOICES = [
    ("created", "Создана"),
    ("accepted", "Принята"),
    ("in_progress", "В работе"),
    ("done", "Готово"),
]


class RepairRequest(models.Model):
    # Храним строками, чтобы не ломать старые заявки
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    issue = models.CharField(max_length=512)
    urgency = models.IntegerField(default=2)
    description = models.TextField(blank=True)

    center = models.ForeignKey(
        ServiceCenter,
        on_delete=models.CASCADE,
        related_name="requests",
    )

    # Клиент
    customer_name = models.CharField(max_length=100, blank=True, default="")
    customer_phone = models.CharField(max_length=32, blank=True, default="")
    agree_to_offer = models.BooleanField(default=False)

    # Служебное
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default="created")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Заявка на ремонт"
        verbose_name_plural = "Заявки на ремонт"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заявка #{self.pk} — {self.brand} {self.model} ({self.status})"


class SupportMessage(models.Model):
    repair_request = models.ForeignKey(
        RepairRequest,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Сообщение поддержки"
        verbose_name_plural = "Сообщения поддержки"
        ordering = ["created_at"]

    def __str__(self):
        return f"Сообщение по заявке #{self.repair_request_id}"
