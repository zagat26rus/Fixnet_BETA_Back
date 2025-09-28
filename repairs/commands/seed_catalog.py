# repairs/management/commands/seed_catalog.py
from django.core.management.base import BaseCommand
from django.db import transaction
from repairs.models import Brand, DeviceModel, RepairIssue, DeviceModelPrice

APPLE_MODELS = [
    # 11–16 + SE и мини/про/макс
    "iPhone 11", "iPhone 11 Pro", "iPhone 11 Pro Max",
    "iPhone 12 mini", "iPhone 12", "iPhone 12 Pro", "iPhone 12 Pro Max",
    "iPhone 13 mini", "iPhone 13", "iPhone 13 Pro", "iPhone 13 Pro Max",
    "iPhone 14", "iPhone 14 Plus", "iPhone 14 Pro", "iPhone 14 Pro Max",
    "iPhone 15", "iPhone 15 Plus", "iPhone 15 Pro", "iPhone 15 Pro Max",
    "iPhone 16", "iPhone 16 Plus", "iPhone 16 Pro", "iPhone 16 Pro Max",
    "iPhone SE (2022)",
]

SAMSUNG_MODELS = [
    # Флагманы S-серии (2023–2025~)
    "Galaxy S23", "Galaxy S23+", "Galaxy S23 Ultra",
    "Galaxy S24", "Galaxy S24+", "Galaxy S24 Ultra",
    # складные
    "Galaxy Z Flip5", "Galaxy Z Fold5",
    "Galaxy Z Flip6", "Galaxy Z Fold6",
    # популярная A-серия последних лет
    "Galaxy A14", "Galaxy A15", "Galaxy A34", "Galaxy A35", "Galaxy A54", "Galaxy A55",
]

REDMI_MODELS = [
    # Redmi / Redmi Note хиты последних поколений
    "Redmi 10", "Redmi 12", "Redmi 13",
    "Redmi Note 10", "Redmi Note 10 Pro",
    "Redmi Note 11", "Redmi Note 11 Pro",
    "Redmi Note 12", "Redmi Note 12 Pro",
    "Redmi Note 13", "Redmi Note 13 Pro",
]

# ВАЖНО: коды совпадают с фронтом
ISSUES = [
    {"code": "screen",   "name": "Экран/дисплей"},
    {"code": "battery",  "name": "Батарея"},
    {"code": "back",     "name": "Корпус/задняя крышка"},
    {"code": "camera",   "name": "Камера"},
    {"code": "charging", "name": "Разъём зарядки"},
    {"code": "water",    "name": "После воды"},
    {"code": "speaker",  "name": "Микрофон/динамик"},
]

# Базовые шаблонные цены (руб.)
DEFAULT_PRICE_BY_ISSUE = {
    "screen":   {"min": 7000, "max": 12000, "hours": 2.0},
    "battery":  {"min": 3000, "max":  6000, "hours": 1.0},
    "back":     {"min": 4000, "max":  9000, "hours": 2.0},
    "camera":   {"min": 3500, "max":  8000, "hours": 1.5},
    "charging": {"min": 2500, "max":  6000, "hours": 1.0},
    "water":    {"min": 5000, "max":  9000, "hours": 3.0},
    "speaker":  {"min": 2000, "max":  5000, "hours": 1.0},
}

class Command(BaseCommand):
    help = "Заполняет бренды, модели и типы неисправностей. Опционально создаёт базовые цены."

    def add_arguments(self, parser):
        parser.add_argument(
            "--with-prices",
            action="store_true",
            help="Также создать DeviceModelPrice для каждой пары модель×неисправность."
        )

    @transaction.atomic
    def handle(self, *args, **opts):
        with_prices = opts.get("with_prices", False)

        # 1) бренды
        apple, _ = Brand.objects.get_or_create(name="Apple")
        samsung, _ = Brand.objects.get_or_create(name="Samsung")
        redmi, _ = Brand.objects.get_or_create(name="Redmi")

        # 2) модели
        created_models = 0
        for name in APPLE_MODELS:
            _, c = DeviceModel.objects.get_or_create(brand=apple, name=name); created_models += int(c)
        for name in SAMSUNG_MODELS:
            _, c = DeviceModel.objects.get_or_create(brand=samsung, name=name); created_models += int(c)
        for name in REDMI_MODELS:
            _, c = DeviceModel.objects.get_or_create(brand=redmi, name=name); created_models += int(c)

        # 3) неисправности
        created_issues = 0
        for item in ISSUES:
            _, c = RepairIssue.objects.get_or_create(code=item["code"], defaults={"name": item["name"]})
            created_issues += int(c)

        self.stdout.write(self.style.SUCCESS(
            f"Brands OK. Models added: +{created_models}, Issues added: +{created_issues}"
        ))

        # 4) дефолтные цены
        if with_prices:
            prices_created = 0
            all_issues = {i.code: i for i in RepairIssue.objects.all()}
            for model in DeviceModel.objects.select_related("brand"):
                for code, tpl in DEFAULT_PRICE_BY_ISSUE.items():
                    issue = all_issues.get(code)
                    if not issue:
                        continue
                    _, created = DeviceModelPrice.objects.get_or_create(
                        device_model=model,
                        issue=issue,
                        defaults={
                            "price_min": tpl["min"],
                            "price_max": tpl["max"],
                            "hours": tpl["hours"],
                        },
                    )
                    prices_created += int(created)
            self.stdout.write(self.style.SUCCESS(
                f"Default prices ensured: +{prices_created} new rows (existing kept intact)"
            ))

        self.stdout.write(self.style.SUCCESS("Seed completed successfully."))
