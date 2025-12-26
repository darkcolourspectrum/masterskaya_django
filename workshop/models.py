from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Client(models.Model):
    full_name = models.CharField(max_length=200, verbose_name='ФИО')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    address = models.TextField(blank=True, verbose_name='Адрес')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.phone})"


class ApplianceType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Тип техники')

    class Meta:
        verbose_name = 'Тип техники'
        verbose_name_plural = 'Типы техники'
        ordering = ['name']

    def __str__(self):
        return self.name


class Appliance(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='appliances', verbose_name='Клиент')
    appliance_type = models.ForeignKey(ApplianceType, on_delete=models.PROTECT, verbose_name='Тип техники')
    brand = models.CharField(max_length=100, verbose_name='Бренд')
    model = models.CharField(max_length=100, verbose_name='Модель')
    serial_number = models.CharField(max_length=100, blank=True, verbose_name='Серийный номер')

    class Meta:
        verbose_name = 'Техника'
        verbose_name_plural = 'Техника'

    def __str__(self):
        return f"{self.appliance_type} {self.brand} {self.model}"


class Component(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название компонента')
    article = models.CharField(max_length=100, unique=True, verbose_name='Артикул')
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], verbose_name='Цена')
    quantity_in_stock = models.IntegerField(default=0, validators=[MinValueValidator(0)], verbose_name='Количество на складе')
    min_stock_level = models.IntegerField(default=5, validators=[MinValueValidator(0)], verbose_name='Минимальный уровень')

    class Meta:
        verbose_name = 'Компонент'
        verbose_name_plural = 'Компоненты'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.article})"

    @property
    def needs_reorder(self):
        return self.quantity_in_stock < self.min_stock_level


class ServiceType(models.Model):
    name = models.CharField(max_length=200, verbose_name='Наименование работы')
    description = models.TextField(blank=True, verbose_name='Описание')
    base_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], verbose_name='Базовая стоимость')

    class Meta:
        verbose_name = 'Вид работы'
        verbose_name_plural = 'Виды работ'
        ordering = ['name']

    def __str__(self):
        return self.name


class RepairOrder(models.Model):
    STATUS_CHOICES = [
        ('received', 'Принято'),
        ('diagnosing', 'Диагностика'),
        ('waiting_parts', 'Ожидание запчастей'),
        ('in_progress', 'В работе'),
        ('completed', 'Выполнено'),
        ('rejected', 'Отказ от ремонта'),
        ('issued', 'Выдано клиенту'),
    ]

    order_number = models.CharField(max_length=50, unique=True, verbose_name='Номер заказа')
    appliance = models.ForeignKey(Appliance, on_delete=models.CASCADE, related_name='repair_orders', verbose_name='Техника')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='repair_orders', verbose_name='Клиент')
    problem_description = models.TextField(verbose_name='Описание проблемы')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='received', verbose_name='Статус')
    master_notes = models.TextField(blank=True, verbose_name='Примечания мастера')
    rejection_reason = models.TextField(blank=True, verbose_name='Причина отказа')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата приёма')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='Дата завершения')
    issued_at = models.DateTimeField(null=True, blank=True, verbose_name='Дата выдачи')

    class Meta:
        verbose_name = 'Заказ на ремонт'
        verbose_name_plural = 'Заказы на ремонт'
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ {self.order_number} - {self.appliance}"

    @property
    def total_cost(self):
        services_total = sum(item.total_price for item in self.service_items.all())
        components_total = sum(item.total_price for item in self.component_items.all())
        return services_total + components_total

    @property
    def is_completed(self):
        return self.status in ['completed', 'rejected', 'issued']


class RepairServiceItem(models.Model):
    repair_order = models.ForeignKey(RepairOrder, on_delete=models.CASCADE, related_name='service_items', verbose_name='Заказ')
    service_type = models.ForeignKey(ServiceType, on_delete=models.PROTECT, verbose_name='Вид работы')
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], verbose_name='Цена')
    quantity = models.DecimalField(max_digits=6, decimal_places=2, default=1, validators=[MinValueValidator(Decimal('0.01'))], verbose_name='Количество')
    notes = models.TextField(blank=True, verbose_name='Примечания')

    class Meta:
        verbose_name = 'Работа в заказе'
        verbose_name_plural = 'Работы в заказе'

    def __str__(self):
        return f"{self.service_type.name} для заказа {self.repair_order.order_number}"

    @property
    def total_price(self):
        return self.price * self.quantity


class RepairComponentItem(models.Model):
    repair_order = models.ForeignKey(RepairOrder, on_delete=models.CASCADE, related_name='component_items', verbose_name='Заказ')
    component = models.ForeignKey(Component, on_delete=models.PROTECT, verbose_name='Компонент')
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], verbose_name='Цена')
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)], verbose_name='Количество')
    was_purchased = models.BooleanField(default=False, verbose_name='Закуплено отдельно')

    class Meta:
        verbose_name = 'Компонент в заказе'
        verbose_name_plural = 'Компоненты в заказе'

    def __str__(self):
        return f"{self.component.name} для заказа {self.repair_order.order_number}"

    @property
    def total_price(self):
        return self.price * self.quantity


class ComponentPurchase(models.Model):
    component = models.ForeignKey(Component, on_delete=models.PROTECT, verbose_name='Компонент')
    quantity = models.IntegerField(validators=[MinValueValidator(1)], verbose_name='Количество')
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], verbose_name='Цена закупки')
    supplier = models.CharField(max_length=200, blank=True, verbose_name='Поставщик')
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата закупки')
    notes = models.TextField(blank=True, verbose_name='Примечания')

    class Meta:
        verbose_name = 'Закупка компонента'
        verbose_name_plural = 'Закупки компонентов'
        ordering = ['-purchase_date']

    def __str__(self):
        return f"Закупка {self.component.name} - {self.quantity} шт."

    @property
    def total_cost(self):
        return self.purchase_price * self.quantity
