生成数据库迁移文件：
python manage.py makemigrations ShareRide
python manage.py migrate
！若希望重新生成数据库，需要删除 migrantions文件夹下的000X_initial等等 和 db.sqlite3，再执行上面两个

运行：
python manage.py runserver

创建超级用户：
python manage.py createsuperuser
http://127.0.0.1:8000/admin/ 路由下登录超级用户（已经创建了一个，账号、密码都为123456）

创建新APP：
python manage.py startapp ShareRide

目录：

F:.                                          # 项目根目录
│   .gitignore                              # Git 忽略文件，指定不需要提交到版本库的文件或目录
│   db.sqlite3                              # SQLite 数据库文件，Django 默认使用的轻量级数据库
│   help.md                                 # 项目帮助文档或使用说明
│   manage.py                               # Django 管理脚本，用于运行服务器、迁移数据库等
│   README.md                               # 项目简介和使用说明，GitHub 等平台会自动显示该文件内容
│   requirements.txt                        # 项目依赖库清单，可用于 `pip install -r requirements.txt` 安装
│   TestData.txt                            # 测试数据文件，可能用于模拟或测试系统行为
│   update.md                               # 项目更新日志或更新说明文档
│
├───apk                                     # 存放移动端应用安装包（如安卓 APK）和图标资源
│       APPICON.png                         # 移动端应用图标
│       __UNI__2125E58__20250519140745.apk  # 编译后的移动应用 APK 文件（可能是 uni-app 构建）
│
├───CarpoolProject                          # Django 项目的主配置目录
│   │   asgi.py                             # 异步服务器网关接口配置文件（用于部署）
│   │   settings.py                         # Django 项目的全局配置文件（数据库、中间件、应用注册等）
│   │   urls.py                             # 项目级 URL 路由分发入口
│   │   wsgi.py                             # WSGI 接口配置文件（用于部署）
│   │   __init__.py                         # Python 包初始化文件
│   │
│   └───__pycache__                         # Python 编译后的缓存文件夹，加速加载
|
│
├───payment_qrcodes                         # 用于存储支付二维码图片的目录
│       EP4RNQh.png                         # 某笔订单对应的支付二维码图像
│
├───ShareRide                               # 核心应用目录，包含拼车相关功能逻辑
│   │   admin.py                            # Django 后台管理界面配置文件
│   │   apps.py                             # 应用配置文件
│   │   forms.py                            # 定义表单类（如注册、发布拼车等表单）
│   │   models.py                           # 数据模型定义文件（如用户、行程、订单等）
│   │   tests.py                            # 单元测试代码文件
│   │   urls.py                             # 应用级 URL 路由配置
│   │   views.py                            # 视图函数定义文件（业务处理逻辑）
│   │   __init__.py                         # 应用包初始化文件
│   │
│   ├───management                          # 自定义命令管理目录
|   |
│   │
│   ├───migrations                          # Django 迁移文件目录，记录数据库结构变更
│   │   │   0001_initial.py                 # 第一次迁移文件，初始化数据库结构
│   │   │   __init__.py
│   │   └───__pycache__
│   │           0001_initial.cpython-311.pyc
│   │           __init__.cpython-311.pyc
│   │
│   └───__pycache__                         # 编译后的 Python 缓存文件夹
|
│
├───static                                  # 静态文件目录（CSS、JS、图片等）
│   ├───css                                 # 存放各类页面样式表
│   │       auth.css                        # 登录/注册页面样式
│   │       authRegister.css               # 注册页专用样式
│   │       auth_profile.css              # 用户信息页样式
│   │       common.css                     # 全局通用样式
│   │       driver_ongoing_ride.css        # 司机正在进行的行程页样式
│   │       order_detail.css               # 订单详情页样式
│   │       passenger_add_request.css      # 乘客发布请求页样式
│   │       passenger_index.css            # 乘客首页样式
│   │       passenger_ongoing_ride.css     # 乘客进行中行程页样式
│   │       responsive.css                 # 响应式适配样式（支持移动端）
│   │       test.css                       # 测试用样式表
│   │
│   ├───images                              # 项目使用的静态图片资源
│   │       default_avatar.png             # 默认用户头像
│   │       default_qrcode.png             # 默认支付二维码占位图
│   │
│   └───js                                  # 项目用到的 JavaScript 文件目录（暂为空）
│
├───staticfiles                             # Django `collectstatic` 收集的静态文件用于部署
│   ├───admin                               # Django 后台管理页面静态资源
│   │   ├───css                             # 后台使用的样式表
│   │   ├───img                             # 后台使用的图标图片
│   │   └───js                              # 后台使用的 JavaScript 脚本
│   │       ├───admin
│   │       └───vendor
│   │           ├───jquery                 # jQuery 库及授权信息
│   │           ├───select2                # Select2 插件和多语言支持
│   │           └───xregexp                # 正则表达式增强库 xregexp
│   └───css                                 # 收集的前端样式表副本（与 static/css 类似）
│           auth.css
│           authRegister.css
│           common.css
│           passenger_add_request.css
│           passenger_index.css
│           test.css
│
└───templates                               # Django 模板目录（页面 HTML 文件）
    ├───auth                                # 用户相关页面模板
    │       edit_profile.html               # 编辑个人资料页面
    │       login.html                      # 登录页面
    │       profile.html                    # 个人主页
    │       register.html                   # 注册页面
    │       vehicle_confirm_delete.html     # 删除车辆确认页面
    │       vehicle_form.html               # 添加/编辑车辆表单页面
    │       vehicle_list.html               # 车辆列表页面
    │
    ├───driver                              # 司机相关页面模板
    │       accept_request.html             # 司机接受拼车请求页面
    │       index.html                      # 司机首页
    │       ongoing_ride.html               # 司机当前行程页面
    │       orders.html                     # 司机订单列表页面
    │       order_detail.html               # 司机订单详情页
    │
    └───passenger                           # 乘客相关页面模板
            add_request.html                # 乘客发布拼车请求页面
            index.html                      # 乘客首页
            ongoing_ride.html              # 乘客进行中行程页面
            orders.html                     # 乘客订单列表页面
            order_detail.html               # 乘客订单详情页面

