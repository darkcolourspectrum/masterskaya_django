from django.core.management.base import BaseCommand
from workshop.models import Client, Appliance, ApplianceType, RepairOrder, RepairServiceItem, RepairComponentItem, ServiceType, Component
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta


class Command(BaseCommand):
    help = 'Создание тестовых данных'

    def handle(self, *args, **kwargs):
        client1 = Client.objects.create(
            full_name='Иванов Иван Иванович',
            phone='+7 (999) 123-45-67',
            email='ivanov@example.com',
            address='г. Москва, ул. Ленина, д. 1, кв. 10'
        )
        
        client2 = Client.objects.create(
            full_name='Петрова Мария Сергеевна',
            phone='+7 (999) 765-43-21',
            email='petrova@example.com',
            address='г. Москва, пр. Победы, д. 25, кв. 5'
        )
        
        client3 = Client.objects.create(
            full_name='Сидоров Алексей Петрович',
            phone='+7 (999) 555-12-34',
            email='',
            address='г. Москва, ул. Гагарина, д. 15'
        )

        self.stdout.write(self.style.SUCCESS('Созданы клиенты'))

        fridge_type = ApplianceType.objects.get(name='Холодильник')
        washer_type = ApplianceType.objects.get(name='Стиральная машина')
        micro_type = ApplianceType.objects.get(name='Микроволновая печь')
        
        app1 = Appliance.objects.create(
            client=client1,
            appliance_type=fridge_type,
            brand='Samsung',
            model='RB37J5000SA',
            serial_number='SN123456789'
        )
        
        app2 = Appliance.objects.create(
            client=client1,
            appliance_type=washer_type,
            brand='LG',
            model='F4M5VS4W',
            serial_number='LG987654321'
        )
        
        app3 = Appliance.objects.create(
            client=client2,
            appliance_type=fridge_type,
            brand='Bosch',
            model='KGN39VL17R',
            serial_number='BOSCH111222'
        )
        
        app4 = Appliance.objects.create(
            client=client3,
            appliance_type=micro_type,
            brand='Panasonic',
            model='NN-ST34HWZPE',
            serial_number=''
        )

        self.stdout.write(self.style.SUCCESS('Создана техника'))

        order1 = RepairOrder.objects.create(
            order_number='RP-20241226-100000',
            appliance=app1,
            client=client1,
            problem_description='Не охлаждает. Компрессор не включается.',
            status='in_progress'
        )
        
        diagnosis = ServiceType.objects.get(name='Диагностика')
        compressor_replace = ServiceType.objects.get(name='Замена компрессора')
        
        RepairServiceItem.objects.create(
            repair_order=order1,
            service_type=diagnosis,
            price=diagnosis.base_price,
            quantity=1
        )
        
        RepairServiceItem.objects.create(
            repair_order=order1,
            service_type=compressor_replace,
            price=compressor_replace.base_price,
            quantity=1
        )
        
        compressor = Component.objects.get(article='COMP-001')
        RepairComponentItem.objects.create(
            repair_order=order1,
            component=compressor,
            price=compressor.price,
            quantity=1,
            was_purchased=False
        )
        compressor.quantity_in_stock -= 1
        compressor.save()

        order2 = RepairOrder.objects.create(
            order_number='RP-20241225-150000',
            appliance=app2,
            client=client1,
            problem_description='Не греет воду. Программа стирки не завершается.',
            status='completed',
            completed_at=timezone.now() - timedelta(hours=2)
        )
        
        ten_replace = ServiceType.objects.get(name='Замена ТЭНа')
        RepairServiceItem.objects.create(
            repair_order=order2,
            service_type=diagnosis,
            price=diagnosis.base_price,
            quantity=1
        )
        
        RepairServiceItem.objects.create(
            repair_order=order2,
            service_type=ten_replace,
            price=ten_replace.base_price,
            quantity=1
        )
        
        ten = Component.objects.get(article='TEN-2200')
        RepairComponentItem.objects.create(
            repair_order=order2,
            component=ten,
            price=ten.price,
            quantity=1,
            was_purchased=False
        )
        ten.quantity_in_stock -= 1
        ten.save()

        order3 = RepairOrder.objects.create(
            order_number='RP-20241224-120000',
            appliance=app3,
            client=client2,
            problem_description='Течёт вода из-под дверцы.',
            status='received'
        )

        order4 = RepairOrder.objects.create(
            order_number='RP-20241220-140000',
            appliance=app4,
            client=client3,
            problem_description='Не включается. Перегорела плата управления.',
            status='rejected',
            rejection_reason='Стоимость ремонта превышает стоимость нового изделия. Клиент отказался от ремонта.',
            completed_at=timezone.now() - timedelta(days=2)
        )
        
        RepairServiceItem.objects.create(
            repair_order=order4,
            service_type=diagnosis,
            price=diagnosis.base_price,
            quantity=1
        )

        self.stdout.write(self.style.SUCCESS('Созданы заказы на ремонт'))
        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы!'))
