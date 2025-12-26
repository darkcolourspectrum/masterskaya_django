from django.core.management.base import BaseCommand
from workshop.models import ApplianceType, ServiceType, Component
from decimal import Decimal


class Command(BaseCommand):
    help = 'Создание начальных данных для мастерской'

    def handle(self, *args, **kwargs):
        appliance_types = [
            'Холодильник',
            'Стиральная машина',
            'Микроволновая печь',
            'Посудомоечная машина',
            'Пылесос',
            'Кондиционер',
            'Телевизор',
            'Кофемашина',
            'Мультиварка',
            'Утюг',
        ]
        
        for type_name in appliance_types:
            ApplianceType.objects.get_or_create(name=type_name)
        
        self.stdout.write(self.style.SUCCESS(f'Создано {len(appliance_types)} типов техники'))

        service_types = [
            ('Диагностика', 'Первичная диагностика неисправности', Decimal('500.00')),
            ('Замена компрессора', 'Замена компрессора холодильника', Decimal('3500.00')),
            ('Замена ТЭНа', 'Замена нагревательного элемента', Decimal('1200.00')),
            ('Замена помпы', 'Замена сливного насоса', Decimal('1500.00')),
            ('Чистка фильтров', 'Очистка фильтров и системы', Decimal('800.00')),
            ('Замена платы управления', 'Замена электронной платы', Decimal('2500.00')),
            ('Замена подшипников', 'Замена подшипников барабана', Decimal('2000.00')),
            ('Устранение течи', 'Ремонт системы водоснабжения', Decimal('1000.00')),
            ('Профилактика', 'Профилактическое обслуживание', Decimal('600.00')),
            ('Настройка', 'Настройка и калибровка', Decimal('700.00')),
        ]
        
        for name, description, price in service_types:
            ServiceType.objects.get_or_create(
                name=name,
                defaults={'description': description, 'base_price': price}
            )
        
        self.stdout.write(self.style.SUCCESS(f'Создано {len(service_types)} видов работ'))

        components = [
            ('Компрессор универсальный', 'COMP-001', Decimal('5000.00'), 3, 2),
            ('ТЭН 1800W', 'TEN-1800', Decimal('800.00'), 10, 5),
            ('ТЭН 2200W', 'TEN-2200', Decimal('950.00'), 8, 5),
            ('Помпа сливная', 'PUMP-SL-01', Decimal('600.00'), 12, 5),
            ('Плата управления универсальная', 'PCB-UNI-01', Decimal('3000.00'), 2, 2),
            ('Подшипник 6205', 'BEAR-6205', Decimal('150.00'), 20, 10),
            ('Подшипник 6206', 'BEAR-6206', Decimal('180.00'), 15, 10),
            ('Фильтр воды', 'FILT-H2O-01', Decimal('250.00'), 25, 10),
            ('Ремень приводной', 'BELT-DR-01', Decimal('300.00'), 15, 8),
            ('Термостат', 'TERM-01', Decimal('450.00'), 8, 5),
            ('Датчик температуры', 'SENS-TEMP', Decimal('350.00'), 10, 5),
            ('Уплотнитель двери', 'SEAL-DOOR', Decimal('500.00'), 12, 6),
            ('Реле пусковое', 'RELAY-START', Decimal('200.00'), 18, 8),
            ('Конденсатор', 'CAP-RUN-16', Decimal('180.00'), 20, 10),
            ('Шланг сливной', 'HOSE-DR-2M', Decimal('220.00'), 30, 15),
        ]
        
        for name, article, price, qty, min_level in components:
            Component.objects.get_or_create(
                article=article,
                defaults={
                    'name': name,
                    'price': price,
                    'quantity_in_stock': qty,
                    'min_stock_level': min_level
                }
            )
        
        self.stdout.write(self.style.SUCCESS(f'Создано {len(components)} компонентов'))
        self.stdout.write(self.style.SUCCESS('Начальные данные успешно созданы!'))
