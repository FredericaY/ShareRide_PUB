from django.urls import path
from . import views

urlpatterns = [

    # ---------- 默认跳转 ----------
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),          # 用户登出页面

    # ---------- 用户认证 ----------
    path('login/', views.login_view, name='login'),             # 登录页面
    path('register/', views.register_view, name='register'),    # 注册页面
    path('profile/edit/', views.edit_profile_view,
         name='edit_profile'),  # 用户信息编辑页面
    path('profile/switch-role/', views.switch_user_role_view,
         name='switch_role'),  # 切换角色
    path('profile/vehicles/', views.manage_vehicles_view, name='manage_vehicles'),
    path('profile/vehicles/add/', views.add_vehicle_view, name='add_vehicle'),
    path('profile/vehicles/<int:pk>/edit/',
         views.edit_vehicle_view, name='edit_vehicle'),
    path('profile/vehicles/<int:pk>/delete/',
         views.delete_vehicle_view, name='delete_vehicle'),

    # ---------- 乘客端 ----------
    # 乘客首页：展示请求、跳转添加请求
    path('passenger/', views.passenger_index, name='passenger_index'),
    path('passenger/add-request/', views.passenger_add_request,
         name='passenger_add_request'),              # 添加乘车请求页面
    path('passenger/join-ride/<int:ride_id>/', views.join_ride_view,
         name='join_ride'),                         # 加入拼车行程
    path('passenger/ongoing-ride/', views.passenger_ongoing_ride,
         name='passenger_ongoing_ride'),           # 正在进行的行程
    path('passenger/cancel-request/<int:request_id>/', views.cancel_ride_request,
         name='cancel_ride_request'),
    path('passenger/orders/', views.passenger_orders,
         name='passenger_orders'),                             # 所有订单列表
    path('passenger/order/<int:order_id>/', views.passenger_order_detail,
         name='passenger_order_detail'),   # 单个订单详情
    path('profile/', views.user_profile_view,
         name='user_profile'),                          # 个人信息页

    # ---------- 司机端 ----------
    # 司机首页：查看请求，选择接单
    path('driver/', views.driver_index, name='driver_index'),
    path('driver/accept/<int:request_id>/', views.accept_request_view,
         name='accept_request'),              # 接受乘客请求具体页面
    path('driver/accept-booking/<int:booking_id>/', views.accept_booking_view, name='accept_booking'),
    path('driver/reject-booking/<int:booking_id>/', views.reject_booking_view, name='reject_booking'),
    path('driver/ongoing-ride/', views.driver_ongoing_ride,
         name='driver_ongoing_ride'),                    # 正在进行的行程
    path('driver/update-booking-status/<int:booking_id>/<str:action>/', views.update_booking_status,
         name='update_booking_status'),
    path('driver/ride/<int:ride_id>/toggle-active/', views.toggle_ride_active, name='toggle_ride_active'),
    path('driver/order/<int:order_id>/complete/', views.complete_ride, name='complete_ride'),
    path('driver/orders/', views.driver_orders,
         name='driver_orders'),                                      # 所有订单列表
    path('driver/order/<int:order_id>/', views.driver_order_detail,
         name='driver_order_detail'),            # 单个订单详情
    path('profile/', views.user_profile_view,
         name='user_profile'),                                   # 个人信息页
    path('driver/requests/accept/<int:request_id>/', views.accept_ride_request, name='accept_ride_request'),

     # ---------- 支付 ----------
    path('mark_order_paid/', views.mark_order_paid, name='mark_order_paid'),



]