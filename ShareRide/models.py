from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# --------------------------------------------------
# 1. 用户模型部分，有 CustomUser、Vehicle
# --------------------------------------------------


# -------------------------
# 自定义用户模型（继承 AbstractUser），乘客+司机一体化
# -------------------------
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('driver', '司机'),            # 车主/司机
        ('passenger', '乘客'),         # 普通乘客
    ]

    # username 属性继承自AbstractUser
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name="头像")
    phone_number = models.CharField(max_length=15, unique=True, blank=False, null=False, verbose_name="手机号")
    gender = models.CharField(max_length=10, choices=[('male', '男'), ('female', '女')], blank=True, verbose_name="性别")
    age = models.PositiveIntegerField(null=True, blank=True, verbose_name="年龄")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='passenger', verbose_name="角色")

    # 所谓“驾驶证认证状态”，应该不需要实现驾驶证认证相关的具体功能吧，切换为“司机”只需要让用户填写Vehicle即可了。该属性只给前端用？
    is_verified_driver = models.BooleanField(default=False, verbose_name="驾驶证是否已认证")
    # 只给司机评分
    driver_rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.0, verbose_name="司机评分")
    
    payment_qr_code = models.ImageField(
        upload_to='payment_qrcodes/',
        null=True,
        blank=True,
        verbose_name="收款二维码"
    )


    def __str__(self):  
        return self.username
    
    @property
    def vehicles(self):
        """返回该用户所有绑定车辆"""
        return self.vehicle_set.all()


# -------------------------
# 车辆信息模型（理论上仅“司机”拥有，“乘客”不需要）
# 作为司机才拥有的属性基本在这里，除了评价
# -------------------------
class Vehicle(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vehicles", verbose_name="车主用户")
    license_plate = models.CharField(max_length=20, unique=True, verbose_name="车牌号")
    capacity = models.IntegerField(verbose_name="车辆总座位数")
    model = models.CharField(max_length=50, verbose_name="车型")
    description = models.TextField(blank=True, verbose_name="车辆描述")

    def __str__(self):
        return f"{self.license_plate} - {self.model}"






# --------------------------------------------------
# 2. 拼车模型部分，有 Ride、Booking、RideRequest
#
# ———— Ride
#   一个拼车行程由一个 driver 发起，对应一个 CustomUser（身份为司机）。
#   绑定一辆 vehicle（车辆信息）。
#   一个 Ride 可以有多个 Booking（多个乘客报名加入该行程）。
#
# ———— Booking
#   一个 Booking 是乘客对某个 Ride 的报名申请，对应一个 CustomUser（身份为乘客）。
#   一个乘客（passenger）可以对应多个 Booking。
#   每个 Booking 关联一个 Ride（一对多，多个乘客可报名同一行程）。
#   也就是说，在 Booking 类中记录有某个 Ride 的报名者（乘客），可以 select ride 属性，找到该行程的所有乘客。 
# 
# ———— RideRequest
#   一个乘客主动发起一个拼车请求，等待司机来接单。
#   RideRequest 与 Ride 并不直接关联，但逻辑上，当司机接单后，应创建对应的 Ride 实例。
# --------------------------------------------------

# -------------------------
# 拼车行程的基本信息
# -------------------------
class Ride(models.Model):
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="司机")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, verbose_name="使用车辆")
    origin = models.CharField(max_length=100, verbose_name="起点")
    destination = models.CharField(max_length=100, verbose_name="终点")
    departure_time = models.DateTimeField(verbose_name="出发时间")
    estimated_duration = models.DurationField(verbose_name="预计行程用时", null=True, blank=True)
    available_seats = models.IntegerField(verbose_name="剩余可用座位")
    is_active = models.BooleanField(default=True, verbose_name="是否仍可报名")
    price = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="价格（元/座）")
    allow_luggage = models.BooleanField(default=True, verbose_name="是否允许携带行李")
    notes = models.TextField(blank=True, verbose_name="备注")

    allow_booking = models.BooleanField(default=True, verbose_name="是否允许接客")
    
    def __str__(self):
        return f"{self.origin} → {self.destination} @ {self.departure_time}"


# -------------------------
# 拼车申请（乘客申请加入某次拼车）
# 一个ride可以有多个booking，表示有多名乘客申请加入
# -------------------------
class Booking(models.Model):
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="申请人（乘客）")
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, verbose_name="申请的拼车行程")
    seats_requested = models.IntegerField(verbose_name="申请座位数")
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', '待审核'),
            ('accepted', '已接受'),
            ('rejected', '已拒绝'),
        ],
        default='pending',
        verbose_name="状态"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="申请时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="最后更新时间")
    is_canceled = models.BooleanField(default=False, verbose_name="是否已取消")
    feedback = models.TextField(blank=True, verbose_name="乘客评价")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['passenger', 'ride'], name='unique_booking_per_ride')
        ]

    def __str__(self):
        return f"{self.passenger.username} 申请 {self.seats_requested} 座位（{self.status}）"


# -------------------------
# 拼车请求（由乘客发起，司机接单）
# 乘客发起的拼车请求
# -------------------------
class RideRequest(models.Model):
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="乘客")
    origin = models.CharField(max_length=100, verbose_name="起点")
    destination = models.CharField(max_length=100, verbose_name="终点")
    departure_time = models.DateTimeField(verbose_name="期望出发时间")
    seats_requested = models.PositiveIntegerField(verbose_name="申请座位数")
    notes = models.TextField(blank=True, verbose_name="备注")
    is_taken = models.BooleanField(default=False, verbose_name="是否已被接单")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.passenger.username} 请求从 {self.origin} 到 {self.destination}"



# --------------------------------------------------
# 3. 订单模型部分，有 DriverOrder、PassengerOrder
#
# ———— DriverOrder
#   负责表示一次完整的拼车事件（即一次 Ride 的接单结果）。
#   每个 Ride 对应唯一一个 DriverOrder。
#
# ———— PassengerOrder
#   一个 DriverOrder（主订单）可以对应多个 PassengerOrder（子订单），表示多个乘客共乘一辆车。
#   一个乘客可能发起多个订单，乘坐不同司机的拼车。
#   每一个乘客在一次拼车中的 Booking 对应唯一一个 PassengerOrder，Booking 负责“申请”环节，PassengerOrder 表示“订单状态”。
#   
#   司机订单的状态只关心行程是否结束，乘客订单的状态包括：未支付、已支付、已取消、已完成。
# --------------------------------------------------


class DriverOrder(models.Model):
    ride = models.OneToOneField(Ride, on_delete=models.CASCADE, related_name='driver_order', verbose_name="关联的拼车行程")
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="司机")
    created_at = models.DateTimeField(auto_now_add=True)
    is_completed = models.BooleanField(default=False, verbose_name="行程是否已完成")
    total_income = models.DecimalField(max_digits=8, decimal_places=2, default=0.0, verbose_name="总收入")

    def __str__(self):
        return f"司机订单 #{self.id} - {self.driver.username}"


class PassengerOrder(models.Model):
    driver_order = models.ForeignKey(DriverOrder, on_delete=models.CASCADE, related_name='passenger_orders', verbose_name="关联司机订单")
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="乘客")
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, verbose_name="关联的拼车申请")
    status = models.CharField(
        max_length=20,
        choices=[
            ('ongoing', '进行中'),
            ('unpaid', '未支付'),
            ('paid', '已支付'),
            
            # ('canceled', '已取消'),         # 说实话，可以不实现取消的功能
            # ('completed', '已完成'),
        ],
        default='unpaid',
        verbose_name="订单状态"
    )
    fare = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="应付费用")
    # 计算方式：fare = ride.price * booking.seats_requested


    feedback = models.TextField(blank=True, verbose_name="乘客对司机的评价")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.passenger.username} 的订单 @ {self.driver_order.ride}"
