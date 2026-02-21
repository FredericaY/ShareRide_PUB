from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import Ride, Vehicle, CustomUser, Booking, RideRequest, DriverOrder, PassengerOrder
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import (
    CustomUserRegistrationForm,
    UserProfileUpdateForm,
    VehicleForm
)
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from datetime import datetime
from django.db import transaction
import json
from django.http import JsonResponse

# -----------------------
# 用户认证相关视图
# -----------------------


def login_view(request):
    """
    登录页面视图
    """

    error_message = None
    
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        selected_role = request.POST.get('role', 'passenger')  # 获取用户选择的角色，默认为乘客
        user = authenticate(request, username=username, password=password)

        if user:
            # 如果用户选择的角色与当前角色不同，则切换角色
            if user.role != selected_role:
                user.role = selected_role
                user.save(update_fields=['role'])
                # messages.info(request, f'已切换到{selected_role}身份')
            
            login(request, user)
            if selected_role == 'driver':
                # messages.success(request, f"司机 {user.username}，欢迎回来！")
                return redirect('driver_index')  # 司机跳转到管理预订页面
            else:  # passenger
                # messages.success(request, f"乘客 {user.username}，欢迎回来！")
                return redirect('passenger_index')   # 乘客跳转到行程列表页面
        else:
            #messages.error(request, '用户名或密码错误')
            error_message = '用户名或密码错误'  # 设置错误信息
    return render(request, 'auth/login.html', {'error_message': error_message})

#验证逻辑在forms中实现了，简化register_view
def register_view(request):
    if request.method == 'POST':
        print("POST data:", request.POST)
        form = CustomUserRegistrationForm(request.POST, request.FILES)

        if form.is_valid():
            print(">>> 准备保存用户")
            try:
                user = form.save(commit=True)
                print(">>> 用户保存成功:", user.username)
                login(request, user)
                return redirect('login')
            except Exception as e:
                print("!!! 用户保存失败:", str(e))
        else:
            print("Form errors:", form.errors)

        return render(request, 'auth/register.html', {'form': form})
    else:
        form = CustomUserRegistrationForm()
    return render(request, 'auth/register.html', {'form': form})

# -----------------------
# 乘客端视图
# -----------------------

def passenger_index(request):
    """
    乘客首页，展示当前可用的拼车行程列表
    支持按起点和终点搜索，使用模糊匹配
    """
    # 获取搜索参数
    origin = request.GET.get('origin', '').strip()
    destination = request.GET.get('destination', '').strip()

    # 基础查询：所有活跃的拼车行程
    active_rides = Ride.objects.filter(
        is_active=True,  # 行程仍然可报名
        departure_time__gt=timezone.now(),  # 出发时间在未来
        available_seats__gt=0  # 还有可用座位
    )

    # 排除用户已经加入的行程
    booked_ride_ids = Booking.objects.filter(
        passenger=request.user,
        is_canceled=False  # 确保这个预订没有被取消
    ).values_list('ride_id', flat=True) # 2. 提取这些预订对应的所有 Ride 的 ID
    active_rides = active_rides.exclude(id__in=booked_ride_ids)

    # 如果有搜索参数，添加搜索条件
    if origin:
        active_rides = active_rides.filter(origin__icontains=origin)
    if destination:
        active_rides = active_rides.filter(destination__icontains=destination)

    # 预加载关联数据并排序
    active_rides = active_rides.select_related(
        'driver',  # 预加载司机信息
        'vehicle'  # 预加载车辆信息
    ).order_by('departure_time')  # 按出发时间排序

    context = {
        'rides': active_rides,
        'page_title': '可拼车行程',
        'search_origin': origin,  # 传递搜索参数到模板
        'search_destination': destination,
    }
    return render(request, 'passenger/index.html', context)


@login_required
def passenger_add_request(request):
    """
    添加乘车请求页面（填写起点终点、时间、座位等）
    """
    if request.method == 'POST':
        try:
            # 获取表单数据
            origin = request.POST.get('origin')
            destination = request.POST.get('destination')
            departure_date = request.POST.get('departure_date')
            departure_time = request.POST.get('departure_time')
            seats_requested = int(request.POST.get('seats_requested', 1))
            notes = request.POST.get('notes', '')

            # 验证必填字段
            if not all([origin, destination, departure_date, departure_time]):
                # messages.error(request, '请填写所有必填字段')
                return render(request, 'passenger/add_request.html')

            # 合并日期和时间
            departure_datetime = datetime.strptime(
                f"{departure_date} {departure_time}", 
                "%Y-%m-%d %H:%M"
            )
            departure_datetime = timezone.make_aware(departure_datetime)

            # 验证出发时间
            if departure_datetime <= timezone.now():
                # messages.error(request, '出发时间必须晚于当前时间')
                return render(request, 'passenger/add_request.html')

            # 验证座位数
            if not 1 <= seats_requested <= 4:
                # messages.error(request, '座位数必须在1-4之间')
                return render(request, 'passenger/add_request.html')

            # 创建拼车请求
            ride_request = RideRequest.objects.create(
                passenger=request.user,
                origin=origin,
                destination=destination,
                departure_time=departure_datetime,
                seats_requested=seats_requested,
                notes=notes
            )

            # messages.success(request, '拼车请求发布成功！')
            return redirect('passenger_index')

        except Exception as e:
            # messages.error(request, f'发布请求时发生错误：{str(e)}')
            return render(request, 'passenger/add_request.html')

    return render(request, 'passenger/add_request.html')

@login_required
def get_wechat_qrcode(request, order_id):
    """
    返回当前订单对应司机的微信收款二维码图片地址
    """
    order = get_object_or_404(PassengerOrder.objects.select_related('driver_order__driver'), id=order_id, passenger=request.user)
    qrcode_url = order.driver_order.driver.wechat_qrcode.url if order.driver_order.driver.wechat_qrcode else None
    return JsonResponse({'qrcode_url': qrcode_url})

@login_required
@require_POST
def cancel_ride_request(request, request_id):
    try:
        ride_request = RideRequest.objects.get(id=request_id, passenger=request.user, is_taken=False)
        ride_request.delete()
        return JsonResponse({'success': True})
    except RideRequest.DoesNotExist:
        return JsonResponse({'success': False, 'message': '请求不存在或已被接单'})

import traceback
from django.db.models import Sum

@require_POST
@login_required
def mark_order_paid(request):
    try:
        data = json.loads(request.body)
        order_id = int(data.get('order_id'))  # 确保是整数
        print(f"尝试查找订单 ID: {order_id} 属于用户 {request.user.username}")

        order = PassengerOrder.objects.get(id=order_id, passenger=request.user)
        order.status = 'paid'
        order.save()
        print(f"成功将订单 {order_id} 状态更新为 paid")
        return JsonResponse({'status': 'ok'})

    except ValueError:
        print("order_id 无法转换为整数")
        return JsonResponse({'error': '无效的订单ID'}, status=400)
    except PassengerOrder.DoesNotExist:
        print(f"找不到订单 {order_id} 或不属于用户 {request.user.username}")
        return JsonResponse({'error': '订单不存在或无权限'}, status=404)
    except Exception as e:
        print(f"未知错误：{str(e)}")
        return JsonResponse({'error': str(e)}, status=500)




@login_required
def passenger_ongoing_ride(request):
    """
    正在进行的乘客行程页面，显示：
    1. 已成功加入的拼车行程（PassengerOrder）
    2. 待司机接单的拼车请求（RideRequest）
    3. 已申请但待司机确认的加入请求（Booking）
    """
    # 1. 处理乘客订单部分
    orders_qs = PassengerOrder.objects.filter(
        passenger=request.user,
        status__in=['ongoing', 'unpaid'],  # 同时显示未支付的
        driver_order__is_completed=False
    ).select_related(
        'driver_order__ride',
        'driver_order__driver',
        'driver_order__ride__vehicle'
    ).order_by('-created_at')

    ongoing_orders = []
    for order in orders_qs:
        ride = order.driver_order.ride
        driver = order.driver_order.driver
        ongoing_orders.append({
            'id': order.id,
            'status': order.status,
            'origin': ride.origin,
            'destination': ride.destination,
            'departure_time': ride.departure_time,
            'vehicle': ride.vehicle,
            'fare': order.fare,
            'driver': driver,
            'show_payment': order.status == 'unpaid',
            'qrcode_url': driver.payment_qr_code.url if driver.payment_qr_code else None 
        })

    # 2. 待接单请求部分
    pending_requests = RideRequest.objects.filter(
        passenger=request.user,
        is_taken=False,
        # departure_time__gt=timezone.now()
    ).order_by('-created_at')

    # 3. 【新增逻辑】获取待司机确认的加入请求 (Booking)
    pending_bookings_qs = Booking.objects.filter(
        passenger=request.user,
        status='pending'
    ).order_by('-created_at')

    # 手动创建一个列表来存放处理后的数据
    pending_bookings_list = []
    for booking in pending_bookings_qs:
        ride = booking.ride
        # 根据 models.py 的结构，从 ride -> DriverOrder -> CustomUser 获取司机信息
        driver = ride.driver
        pending_bookings_list.append({
            'id': booking.id,
            'ride': ride,       # 把整个 ride 对象传过去
            'driver': driver,   # 把整个 driver 对象传过去
        })

    return render(request, 'passenger/ongoing_ride.html', {
        'ongoing_orders': ongoing_orders,
        'pending_requests': pending_requests,
        'pending_bookings': pending_bookings_list, # 传递我们手动创建的列表
        'page_title': '当前行程'
    })

@login_required
def passenger_orders(request):
    """
    乘客订单列表页面，展示所有订单信息（进行中 + 已完成）
    """
    user = request.user
    orders = PassengerOrder.objects.select_related(
        'booking', 'driver_order__ride'
    ).filter(passenger=user).order_by('-driver_order__ride__departure_time')

    order_list = []
    for order in orders:
        ride = order.driver_order.ride
        booking = order.booking
        ride_date = ride.departure_time.date()
        ride_time = ride.departure_time.time()
        total_price = order.fare
        booking_status = booking.status  # pending/accepted/rejected
        order_status = order.status      # ongoing/unpaid/paid

        # 状态解释逻辑
        if order_status == 'ongoing':
            main_status = '进行中'
            sub_status = dict(booking._meta.get_field('status').choices).get(booking_status, '')
        else:
            main_status = '已完成'
            sub_status = dict(order._meta.get_field('status').choices).get(order_status, '')

        order_list.append({
            'id': order.id,
            'date': ride_date,
            'time': ride_time.strftime('%H:%M'),
            'origin': ride.origin,
            'destination': ride.destination,
            'seats': booking.seats_requested,
            'fare': total_price,
            'main_status': main_status,
            'sub_status': sub_status,
        })

    context = {'orders': order_list}
    return render(request, 'passenger/orders.html', context)

@login_required
def passenger_order_detail(request, order_id):
    """
    乘客订单详情页面，显示单个订单详细信息
    """
    order = get_object_or_404(
        PassengerOrder.objects.select_related(
            'booking', 'driver_order__ride__vehicle', 'driver_order__driver'
        ),
        id=order_id,
        passenger=request.user
    )
    return render(request, 'passenger/order_detail.html', {'order': order})


def passenger_profile(request):
    """
    乘客个人信息页面
    """
    return render(request, 'passenger/profile.html')


# -----------------------
# 司机端视图
# -----------------------
def driver_required(view_func):
    """
    装饰器，用于检查用户是否为司机角色。
    """
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if request.user.role != 'driver':
            # messages.error(request, "只有司机才能访问此页面。")
            return redirect('user_profile')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def accept_request_view(request, request_id):
    """
    处理司机接单的逻辑页面
    """
    context = {'request_id': request_id}
    return render(request, 'driver/accept_request.html', context)

@login_required
def driver_ongoing_ride(request):
    """
    司机端『当前行程』：
        1) 只允许 driver 访问
        2) 取出自己尚未完成 (is_completed=False) 的 DriverOrder（若有多条，取最近一条）
        3) 提供：pending_bookings / accepted_bookings 等变量给模板
    """
    # 如果不是司机，跳回乘客首页
    if request.user.role != 'driver':
        return redirect('passenger_index')

    # 司机当前未完成的订单（通常 0~1 条）
    driver_order = (
        DriverOrder.objects
        .filter(driver=request.user, is_completed=False)
        .select_related('ride', 'ride__vehicle')
        .order_by('ride__departure_time')
        .first()
    )

    if driver_order:
        ongoing_ride = driver_order.ride

        pending_bookings = (
            Booking.objects
            .filter(ride=ongoing_ride, status='pending')
            .select_related('passenger')
            .order_by('created_at')
        )

        accepted_bookings = (
            Booking.objects
            .filter(ride=ongoing_ride, status='accepted')
            .select_related('passenger')
            .order_by('created_at')
        )

        context = {
            'ongoing_orders': True,          # 让模板的 {% if ongoing_orders %} 成立
            'ongoing_ride': ongoing_ride,
            'driver_order': driver_order,
            'pending_bookings': pending_bookings,
            'accepted_bookings': accepted_bookings,
        }
    else:
        # 当前没有进行中的行程
        context = {
            'ongoing_orders': False
        }


    return render(request, 'driver/ongoing_ride.html', context)

@login_required
def update_booking_status(request, booking_id, action):
    """
    司机端：接受 / 拒绝乘客申请
    action = 'accept' | 'reject'
    HTML 中两个按钮均指向此视图。
    """
    if request.user.role != 'driver':
        # messages.error(request, "只有司机才能执行该操作")
        return redirect('passenger_index')

    booking = get_object_or_404(Booking.objects.select_related('ride'), id=booking_id)
    ride = booking.ride

    # 非本司机直接拒绝
    if ride.driver != request.user:
        # messages.error(request, "您不是此行程的司机")
        return redirect('driver_ongoing_ride')

    if booking.status != 'pending':
        # messages.info(request, "该申请已处理")
        return redirect('driver_ongoing_ride')

    # 原子事务，避免并发问题
    with transaction.atomic():
        if action == 'accept':
            booking.status = 'accepted'
            booking.save()

            # 创建 / 获取 DriverOrder
            driver_order, _ = DriverOrder.objects.get_or_create(
                ride=ride, driver=request.user, defaults={'is_completed': False}
            )

            # 创建 / 获取 PassengerOrder（防止重复创建导致 UNIQUE 报错）
            fare = ride.price * booking.seats_requested
            PassengerOrder.objects.get_or_create(
                driver_order=driver_order,
                passenger=booking.passenger,
                booking=booking,
                defaults={
                    'fare': fare,
                    'status': 'unpaid'
                }
            )

            # 更新可用座位
            ride.available_seats -= booking.seats_requested
            if ride.available_seats <= 0:
                ride.is_active = False
            ride.save()

            # messages.success(request, "已接受乘客申请")
        elif action == 'reject':
            booking.status = 'rejected'
            booking.save()

            # 释放座位
            ride.available_seats += booking.seats_requested
            ride.is_active = True
            ride.save()

            # messages.success(request, "已拒绝乘客申请")

    return redirect('driver_ongoing_ride')

@login_required
def toggle_ride_active(request, ride_id):
    """
    司机端：切换是否继续接客
    """
    if request.method == 'POST' and request.user.role == 'driver':
        ride = get_object_or_404(Ride, id=ride_id, driver=request.user)
        ride.is_active = not ride.is_active
        ride.save(update_fields=['is_active'])
    return redirect('driver_ongoing_ride')

@login_required
def complete_ride(request, order_id):
    """
    司机端：标记行程完成
    同时将所有处于 ongoing 状态的乘客订单更新为 unpaid
    """
    if request.method == 'POST' and request.user.role == 'driver':
        driver_order = get_object_or_404(
            DriverOrder.objects.select_related('ride').prefetch_related('passenger_orders'),
            id=order_id,
            driver=request.user
        )

        if not driver_order.is_completed:
            # 标记司机订单为已完成
            driver_order.is_completed = True
            driver_order.save(update_fields=['is_completed'])

            # 关闭拼车行程的接客状态
            ride = driver_order.ride
            ride.is_active = False
            ride.save(update_fields=['is_active'])

            # 将所有 ongoing 的乘客订单状态改为 unpaid
            updated_count = driver_order.passenger_orders.filter(status='ongoing')\
                .update(status='unpaid')
            print(f">>> 共更新 {updated_count} 条乘客订单状态为 unpaid")

    return redirect('driver_ongoing_ride')


@driver_required
def driver_orders(request):
    user = request.user

    orders = (
        DriverOrder.objects
        .filter(driver=user)
        .select_related('ride')
        .prefetch_related('ride__booking_set', 'passenger_orders')
        .order_by('-ride__departure_time')
    )

    order_list = []
    for order in orders:
        ride = order.ride
        accepted_bookings = ride.booking_set.filter(status='accepted')
        seats_taken = sum(b.seats_requested for b in accepted_bookings)
        seats_total = ride.vehicle.capacity

        paid_count = order.passenger_orders.filter(status='paid').count()
        unpaid_count = order.passenger_orders.exclude(status='paid').count()

        all_paid = paid_count > 0 and unpaid_count == 0
        highlight_status = "success" if order.is_completed and all_paid else "normal"

        order_list.append({
            'id': order.id,
            'date': ride.departure_time.date(),
            'origin': ride.origin,
            'destination': ride.destination,
            'total_income': order.total_income,
            'main_status': '已完成' if order.is_completed else '进行中',
            'sub_status': '全部乘客已支付' if all_paid and order.is_completed else f'{paid_count}人已支付 / {unpaid_count}人未支付',
            'highlight_status': highlight_status,  
            'passenger_summary': f'{seats_taken}/{seats_total}',
        })

    return render(request, 'driver/orders.html', {'orders': order_list})



@login_required
def driver_order_detail(request, order_id):
    """
    司机订单详情页面，展示该行程信息、所有乘客及其支付状态
    """
    driver_order = get_object_or_404(
        DriverOrder.objects.select_related('ride', 'ride__vehicle').prefetch_related('passenger_orders__passenger'),
        id=order_id,
        driver=request.user
    )

    passengers = []
    for po in driver_order.passenger_orders.all():
        passengers.append({
            'username': po.passenger.username,
            'avatar': po.passenger.avatar.url if po.passenger.avatar else None,
            'phone': po.passenger.phone_number,
            'seats': po.booking.seats_requested,
            'status': po.status,
            'fare': po.fare,
        })

    context = {
        'driver_order': driver_order,
        'ride': driver_order.ride,
        'vehicle': driver_order.ride.vehicle,
        'passengers': passengers,
    }
    return render(request, 'driver/order_detail.html', context)

def driver_profile(request):
    """
    司机个人信息页面
    """
    return render(request, 'driver/profile.html')


def logout_view(request):
    logout(request)
    # messages.info(request, '您已成功登出')
    return redirect('login')


@login_required
def user_profile_view(request):
    # request.user 就是当前登录的 CustomUser 对象
    user = request.user
    context = {
        'current_user_profile': user
    }
    return render(request, 'auth/profile.html', context)


@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        form = UserProfileUpdateForm(
            request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            # messages.success(request, '您的个人信息已成功更新！')
            return redirect('user_profile')
        else:
            pass# messages.error(request, '请检查表单中的错误。')
    else:
        form = UserProfileUpdateForm(instance=request.user)

    context = {
        'form': form,
        'page_title': '修改个人信息'  # 用于模板中的标题
    }
    return render(request, 'auth/edit_profile.html', context)


@login_required
@require_POST  # 确保这个操作只能通过POST请求进行
def switch_user_role_view(request):
    user = request.user
    try:
        if user.role == 'passenger':
            user.role = 'driver'
            # messages.success(request, "您的身份已成功切换为【司机】。")
        elif user.role == 'driver':
            user.role = 'passenger'
            # messages.success(request, "您的身份已成功切换为【乘客】。")
        else:
            # 绝对不可能！
            # messages.error(request, "无法识别当前用户角色或角色状态异常。")
            return redirect('user_profile')

        user.save(update_fields=['role'])
    except Exception as e:
        pass# messages.error(request, f"切换身份时发生错误：{e}")

    return redirect('user_profile')





@driver_required
def manage_vehicles_view(request):
    vehicles = Vehicle.objects.filter(owner=request.user).order_by('-id')
    context = {
        'vehicles': vehicles,
        'page_title': '管理我的车辆'
    }
    return render(request, 'auth/vehicle_list.html', context)


@driver_required
def add_vehicle_view(request):
    if request.method == 'POST':
        form = VehicleForm(request.POST)
        if form.is_valid():
            vehicle = form.save(commit=False)
            vehicle.owner = request.user
            vehicle.save()
            # messages.success(request, f"车辆 {vehicle.license_plate} 添加成功！")
            return redirect('manage_vehicles')
        else:
            pass# messages.error(request, "请检查表单中的错误。")
    else:
        form = VehicleForm()
    context = {
        'form': form,
        'page_title': '添加新车辆',
        'form_title': '填写车辆信息'
    }
    return render(request, 'auth/vehicle_form.html', context)


@driver_required
def edit_vehicle_view(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if vehicle.owner != request.user:
        # return HttpResponseForbidden("你没有权限编辑这辆车。")
        # messages.error(request, "你没有权限编辑这辆车。")
        return redirect('manage_vehicles')

    if request.method == 'POST':
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            form.save()
            # messages.success(request, f"车辆 {vehicle.license_plate} 信息更新成功！")
            return redirect('manage_vehicles')
        else:
            pass# messages.error(request, "请检查表单中的错误。")
    else:
        form = VehicleForm(instance=vehicle)
    context = {
        'form': form,
        'vehicle': vehicle,  # 用于模板中显示正在编辑的车辆信息
        'page_title': f'编辑车辆 - {vehicle.license_plate}',
        'form_title': f'编辑车辆信息: {vehicle.license_plate}'
    }
    return render(request, 'auth/vehicle_form.html', context)


@driver_required
def delete_vehicle_view(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if vehicle.owner != request.user:
        # return HttpResponseForbidden("你没有权限删除这辆车。")
        # messages.error(request, "你没有权限删除这辆车。")
        return redirect('manage_vehicles')

    if request.method == 'POST':
        license_plate = vehicle.license_plate
        vehicle.delete()
        # messages.success(request, f"车辆 {license_plate} 已成功删除。")
        return redirect('manage_vehicles')
    context = {
        'vehicle': vehicle,
        'page_title': f'确认删除车辆 - {vehicle.license_plate}'
    }
    return render(request, 'auth/vehicle_confirm_delete.html', context)


@login_required
def join_ride_view(request, ride_id):
    """
    处理乘客加入拼车行程的请求
    """
    if request.method == 'POST':
        try:
            ride = get_object_or_404(Ride, id=ride_id)
            seats_requested = int(request.POST.get('seats_requested', 1))

            # 验证行程状态
            if not ride.is_active:
                # messages.error(request, '该行程已结束报名')
                return redirect('passenger_index')
            
            if ride.departure_time <= timezone.now():
                # messages.error(request, '该行程已出发')
                return redirect('passenger_index')
            
            if ride.available_seats < seats_requested:
                # messages.error(request, '可用座位不足')
                return redirect('passenger_index')

            # 检查是否已经报名过
            existing_booking = Booking.objects.filter(
                passenger=request.user,
                ride=ride,
                is_canceled=False
            ).first()
            
            if existing_booking:
                # messages.error(request, '您已经报名过该行程')
                return redirect('passenger_index')

            # 立即减少可用座位数
            # ride.available_seats -= seats_requested
            # if ride.available_seats == 0:
            #     ride.is_active = False
            # ride.save()

            # 创建报名记录
            booking = Booking.objects.create(
                passenger=request.user,
                ride=ride,
                seats_requested=seats_requested,
                status='pending'  # 待司机审核
            )

            # messages.success(request, '报名成功，等待司机审核')
            return redirect('passenger_ongoing_ride')

        except Exception as e:
            # messages.error(request, f'报名失败：{str(e)}')
            return redirect('passenger_index')

    return redirect('passenger_index')


@login_required
def accept_booking_view(request, booking_id):
    """
    司机接受乘客的拼车申请
    """
    if request.method == 'POST':
        try:
            booking = get_object_or_404(Booking, id=booking_id)
            ride = booking.ride

            # 验证司机身份
            if request.user != ride.driver:
                # messages.error(request, '您不是该行程的司机')
                return redirect('driver_index')

            # 验证行程状态
            if not ride.is_active:
                # messages.error(request, '该行程已结束报名')
                return redirect('driver_index')

            # 更新报名状态
            booking.status = 'accepted'
            booking.save()

            # 创建司机订单（如果不存在）
            driver_order, created = DriverOrder.objects.get_or_create(
                ride=ride,
                driver=request.user,
                defaults={'is_completed': False}
            )

            # 创建乘客订单
            fare = ride.price * booking.seats_requested
            PassengerOrder.objects.create(
                driver_order=driver_order,
                passenger=booking.passenger,
                booking=booking,
                status='unpaid',
                fare=fare
            )

            # messages.success(request, '已接受乘客的拼车申请')
            return redirect('driver_ongoing_ride')

        except Exception as e:
            # messages.error(request, f'接受申请失败：{str(e)}')
            return redirect('driver_index')

    return redirect('driver_index')


@login_required
def reject_booking_view(request, booking_id):
    """
    司机拒绝乘客的拼车申请
    """
    if request.method == 'POST':
        try:
            booking = get_object_or_404(Booking, id=booking_id)
            ride = booking.ride

            # 验证司机身份
            if request.user != ride.driver:
                # messages.error(request, '您不是该行程的司机')
                return redirect('driver_index')

            # 更新报名状态
            booking.status = 'rejected'
            booking.save()

            # 释放座位
            ride.available_seats += booking.seats_requested
            if not ride.is_active and ride.available_seats > 0:
                ride.is_active = True
            ride.save()

            # messages.success(request, '已拒绝乘客的拼车申请')
            return redirect('driver_index')

        except Exception as e:
            # messages.error(request, f'拒绝申请失败：{str(e)}')
            return redirect('driver_index')

    return redirect('driver_index')

@login_required
def driver_index(request):
    """
    显示所有未被接单的乘客拼车请求，并支持搜索。
    仅对司机角色用户开放。
    """
    if request.user.role != 'driver':
        # Optional: Redirect non-drivers to another page
        return redirect('passenger_index') 

    origin = request.GET.get('origin', '')
    destination = request.GET.get('destination', '')

    # 查询所有未被接单的请求
    ride_requests = RideRequest.objects.filter(is_taken=False).order_by('-created_at')

    # 根据起点和终点进行搜索
    if origin:
        ride_requests = ride_requests.filter(origin__icontains=origin)
    if destination:
        ride_requests = ride_requests.filter(destination__icontains=destination)

    context = {
        'ride_requests': ride_requests,
        'search_origin': origin,
        'search_destination': destination
    }
    return render(request, 'driver/index.html', context)


@login_required
def accept_ride_request(request, request_id):
    """
    处理司机接受拼车请求的逻辑。
    """
    if request.method == 'POST' and request.user.role == 'driver':
        ride_request = get_object_or_404(RideRequest, id=request_id, is_taken=False)
        
        # 从表单获取车辆ID和价格
        vehicle_id = request.POST.get('vehicle_id')
        price = request.POST.get('price')

        if not vehicle_id or not price:
            # Handle error: vehicle or price not provided
            return redirect('driver_requests') 

        vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.user)
        
        # 检查车辆座位是否足够
        if vehicle.capacity < ride_request.seats_requested:
            return redirect('driver_requests')

        # 1. 创建新的 Ride
        new_ride = Ride.objects.create(
            driver=request.user,
            vehicle=vehicle,
            origin=ride_request.origin,
            destination=ride_request.destination,
            departure_time=ride_request.departure_time,
            available_seats=vehicle.capacity - ride_request.seats_requested,
            price=price,
            is_active=True, 
            allow_booking=True
        )

        # 2. 创建 Booking
        booking = Booking.objects.create(
            passenger=ride_request.passenger,
            ride=new_ride,
            seats_requested=ride_request.seats_requested,
            status='accepted' # Automatically accepted
        )
        
        # 3. 创建 DriverOrder 和 PassengerOrder
        driver_order = DriverOrder.objects.create(
            ride=new_ride,
            driver=request.user,
            total_income=float(price) * ride_request.seats_requested
        )

        PassengerOrder.objects.create(
            driver_order=driver_order,
            passenger=ride_request.passenger,
            booking=booking,
            fare=float(price) * ride_request.seats_requested,
            status='unpaid'
        )

        # 4. 标记原请求为已接单
        ride_request.is_taken = True
        ride_request.save()

        return redirect('driver_ongoing_ride')

    return redirect('driver_index')