# ShareRide - 拼车应用

# ShareRide - Carpooling Application

## 项目简介 / Project Overview

ShareRide 是一个基于 Django 的拼车应用，帮助用户高效地寻找和分享拼车机会。该项目实现了完整的拼车生态系统，包括用户注册、车辆管理、行程发布、乘客预订和订单管理等功能。

ShareRide is a Django-based carpooling application that helps users find and share rides efficiently. The project implements a complete carpooling ecosystem, including user registration, vehicle management, ride publishing, passenger booking, and order management.

## 主要功能 / Key Features

- **用户认证和角色管理** / **User Authentication and Role Management**
  - 支持乘客和司机两种角色切换
  - 自定义用户模型，包含头像、手机号、性别、年龄等信息
  - 司机身份验证（驾驶证信息）

- **车辆管理** / **Vehicle Management**
  - 司机可绑定多辆车辆
  - 车辆信息包括车牌号、车型、座位数、描述等

- **拼车行程系统** / **Ride Management System**
  - 司机发布拼车行程（起点、终点、出发时间、价格等）
  - 乘客搜索和预订行程
  - 实时座位管理

- **预订和订单系统** / **Booking and Order System**
  - 乘客申请加入行程
  - 司机审核申请（接受/拒绝）
  - 订单状态跟踪（进行中、未支付、已支付）
  - 支付二维码展示

- **地图集成** / **Map Integration**
  - 集成高德地图API
  - 地点搜索和选择功能

## 技术栈 / Technology Stack

### 后端 / Backend
- **Django 5.0.2** - Web框架
- **SQLite** - 数据库
- **Pillow** - 图像处理

### 前端 / Frontend
- **HTML5/CSS3** - 页面结构和样式
- **JavaScript** - 交互功能
- **Bootstrap 5** - UI框架
- **高德地图API** - 地图服务

### 开发工具 / Development Tools
- **Python 3.8+** - 编程语言
- **Django Crispy Forms** - 表单渲染
- **Django Widget Tweaks** - 表单定制

## 环境要求 / Prerequisites

- Python 3.8 或更高版本 / Python 3.8 or higher
- pip (Python包管理器) / pip (Python package installer)

## 安装步骤 / Installation Steps

1. **克隆项目** / **Clone the repository**
```bash
git clone [your-repository-url]
cd ShareRide
```

2. **创建虚拟环境** / **Create virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **安装依赖** / **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **数据库设置** / **Database setup**
```bash
python manage.py makemigrations ShareRide
python manage.py migrate
```

5. **创建管理员账户** / **Create superuser**
```bash
python manage.py createsuperuser
```

## 运行应用 / Running the Application

1. **启动开发服务器** / **Start development server**
```bash
python manage.py runserver
```

2. **访问应用** / **Access the application**
打开浏览器访问 `http://127.0.0.1:8000/`

## 项目结构 / Project Structure

```
ShareRide/
├── CarpoolProject/          # 主项目配置 / Main project configuration
│   ├── settings.py         # Django设置 / Django settings
│   ├── urls.py            # URL路由 / URL routing
│   └── wsgi.py            # WSGI配置 / WSGI configuration
├── ShareRide/              # 主应用 / Main application
│   ├── models.py          # 数据模型 / Database models
│   ├── views.py           # 视图逻辑 / View logic
│   ├── forms.py           # 表单定义 / Form definitions
│   ├── urls.py            # 应用路由 / App routing
│   └── admin.py           # 管理界面 / Admin interface
├── templates/              # HTML模板 / HTML templates
│   ├── auth/              # 认证相关模板 / Authentication templates
│   ├── driver/            # 司机端模板 / Driver templates
│   └── passenger/         # 乘客端模板 / Passenger templates
├── static/                 # 静态文件 / Static files
│   ├── css/               # 样式文件 / CSS files
│   ├── images/            # 图片资源 / Image assets
│   └── js/                # JavaScript文件 / JavaScript files
├── media/                 # 用户上传文件 / User uploaded files
└── requirements.txt       # Python依赖 / Python dependencies
```

## API集成 / API Integration

该项目使用高德地图API提供位置服务。请注意，API功能需要有效的API密钥和足够的余额。

The project uses Amap (高德地图) API for location services. Note that API functionality requires a valid API key with sufficient balance.

## 开发说明 / Development Notes

- 项目使用SQLite作为默认数据库
- 静态文件从 `static/` 目录提供服务
- 模板文件位于 `templates/` 目录

- The project uses SQLite as the default database
- Static files are served from the `static/` directory
- Templates are located in the `templates/` directory

## 贡献指南 / Contributing

1. Fork 本仓库 / Fork the repository
2. 创建功能分支 / Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. 提交更改 / Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 / Push to the branch (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request / Create a Pull Request

## 许可证 / License

本项目采用 MIT 许可证 / This project is licensed under the MIT License.

## 联系方式 / Contact

如有问题或建议，请通过以下方式联系：
For questions or suggestions, please contact via:

- 项目地址 / Project URL: [your-repository-url]
- 邮箱 / Email: [your-email@example.com]