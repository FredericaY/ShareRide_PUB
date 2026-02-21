from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from ShareRide.models import CustomUser, Vehicle, Ride
from decimal import Decimal

CustomUser = get_user_model()

class Command(BaseCommand):
    help = 'Load test data for ShareRide application'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating test data...')

        # 创建测试用户
        # 创建司机用户
        driver1, created = CustomUser.objects.get_or_create(
            username='driver1',
            defaults={
                'email': 'driver1@example.com',
                'phone_number': '13800138001',
                'role': 'driver',
                'is_verified_driver': True,
                'driver_rating': Decimal('4.8')
            }
        )
        if created:
            driver1.set_password('123456')
            driver1.save()
            self.stdout.write('Created driver1 user')

        driver2, created = CustomUser.objects.get_or_create(
            username='driver2',
            defaults={
                'email': 'driver2@example.com',
                'phone_number': '13800138002',
                'role': 'driver',
                'is_verified_driver': True,
                'driver_rating': Decimal('4.9')
            }
        )
        if created:
            driver2.set_password('123456')
            driver2.save()
            self.stdout.write('Created driver2 user')

        # 创建乘客用户
        passenger1, created = CustomUser.objects.get_or_create(
            username='passenger1',
            defaults={
                'email': 'passenger1@example.com',
                'phone_number': '13800138003',
                'role': 'passenger'
            }
        )
        if created:
            passenger1.set_password('123456')
            passenger1.save()
            self.stdout.write('Created passenger1 user')

        # 创建车辆
        vehicle1, created = Vehicle.objects.get_or_create(
            license_plate='京A12345',
            defaults={
                'owner': driver1,
                'model': 'Toyota Camry',
                'capacity': 4,
                'description': '舒适型轿车，适合长途出行'
            }
        )
        if created:
            self.stdout.write('Created vehicle1')

        vehicle2, created = Vehicle.objects.get_or_create(
            license_plate='京B67890',
            defaults={
                'owner': driver2,
                'model': 'Honda Accord',
                'capacity': 5,
                'description': '宽敞型轿车，后备箱空间大'
            }
        )
        if created:
            self.stdout.write('Created vehicle2')

        # 创建拼车行程
        # 未来24小时内的行程
        now = timezone.now()
        
        # 司机1的行程
        ride1, created = Ride.objects.get_or_create(
            driver=driver1,
            vehicle=vehicle1,
            departure_time=now + timedelta(hours=2),
            defaults={
                'origin': '清华大学',
                'destination': '北京大学',
                'available_seats': 3,
                'price': Decimal('15.00'),
                'is_active': True,
                'notes': '途经中关村，可以顺路接送'
            }
        )
        if created:
            self.stdout.write('Created ride1')

        ride2, created = Ride.objects.get_or_create(
            driver=driver1,
            vehicle=vehicle1,
            departure_time=now + timedelta(hours=5),
            defaults={
                'origin': '西直门',
                'destination': '天安门',
                'available_seats': 2,
                'price': Decimal('20.00'),
                'is_active': True,
                'notes': '走二环路，避开拥堵路段'
            }
        )
        if created:
            self.stdout.write('Created ride2')

        # 司机2的行程
        ride3, created = Ride.objects.get_or_create(
            driver=driver2,
            vehicle=vehicle2,
            departure_time=now + timedelta(hours=3),
            defaults={
                'origin': '国贸',
                'destination': '望京',
                'available_seats': 4,
                'price': Decimal('25.00'),
                'is_active': True,
                'notes': '走三环路，全程高速'
            }
        )
        if created:
            self.stdout.write('Created ride3')

        ride4, created = Ride.objects.get_or_create(
            driver=driver2,
            vehicle=vehicle2,
            departure_time=now + timedelta(hours=8),
            defaults={
                'origin': '五道口',
                'destination': '西二旗',
                'available_seats': 3,
                'price': Decimal('18.00'),
                'is_active': True,
                'notes': '适合上班族，准时出发'
            }
        )
        if created:
            self.stdout.write('Created ride4')

        self.stdout.write(self.style.SUCCESS('Successfully loaded test data')) 