from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Vehicle, Ride
import re
from datetime import date

# -------------------------
# 用户注册表单（包含基础信息 + 角色选择）
# -------------------------


class CustomUserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='邮箱')
    phone_number = forms.CharField(label='手机号')
    gender = forms.ChoiceField(choices=[('male', '男'), ('female', '女')], label='性别')
    age = forms.IntegerField(required=True, label='年龄', min_value=18, max_value=100)
    role = forms.ChoiceField(
        choices=CustomUser.ROLE_CHOICES,
        label='用户类型',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    avatar = forms.ImageField(required=False, label="头像")

    # 司机专属字段
    license_number = forms.CharField(required=False, label='驾驶证号')
    license_expiry = forms.DateField(required=False, label='驾驶证有效期', widget=forms.DateInput(attrs={'type': 'date'}))
    license_image = forms.ImageField(required=False, label='驾驶证照片')

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone_number', 'gender', 'age', 'role', 'avatar',
                  'password1', 'password2', 'license_number', 'license_expiry', 'license_image')

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if not phone.isdigit():
            raise forms.ValidationError("手机号只能包含数字")
        if len(phone) != 11:
            raise forms.ValidationError("手机号必须是11位")
        if not phone.startswith('1'):
            raise forms.ValidationError("手机号必须以1开头")
        return phone

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("两次密码输入不一致")
        if len(password1) < 8:
            raise forms.ValidationError("密码长度至少为8个字符")
        if not any(c.isupper() for c in password1):
            raise forms.ValidationError("密码需包含大写字母")
        if not any(c.islower() for c in password1):
            raise forms.ValidationError("密码需包含小写字母")
        if not any(c.isdigit() for c in password1):
            raise forms.ValidationError("密码需包含数字")
        return password2

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        if role == 'driver':
            license_number = cleaned_data.get('license_number')
            license_expiry = cleaned_data.get('license_expiry')
            license_image = cleaned_data.get('license_image')

            if not license_number:
                self.add_error('license_number', "请输入驾驶证号")
            elif not license_number.isdigit():
                self.add_error('license_number', "驾驶证号只能包含数字")
            elif len(license_number) != 12:
                self.add_error('license_number', "驾驶证号必须是12位数字")

            if not license_expiry:
                self.add_error('license_expiry', "请输入驾驶证有效期")
            elif license_expiry < date.today():
                self.add_error('license_expiry', "驾驶证已过期")

            if not license_image:
                self.add_error('license_image', "请上传驾驶证照片")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        user.gender = self.cleaned_data['gender']
        user.age = self.cleaned_data['age']
        user.role = self.cleaned_data['role']
        user.avatar = self.cleaned_data.get('avatar')

        if user.role == 'driver':
            user.license_number = self.cleaned_data.get('license_number')
            user.license_expiry = self.cleaned_data.get('license_expiry')
            user.license_image = self.cleaned_data.get('license_image')
            
            # 如果所有必要信息都已填写且驾驶证未过期，则标记为已认证
            if (user.license_number and user.license_expiry and user.license_image and 
                user.license_expiry > date.today()):
                user.is_verified_driver = True
            else:
                user.is_verified_driver = False

        if commit:
            user.save()
        return user



class UserProfileUpdateForm(forms.ModelForm):
    gender = forms.ChoiceField(
        choices=CustomUser._meta.get_field('gender').choices,
        widget=forms.RadioSelect,
        required=False,
        label="性别"
    )
    age = forms.IntegerField(required=False, label="年龄", min_value=0)
    avatar = forms.ImageField(required=False, label="头像")
    payment_qr_code = forms.ImageField(
        required=False,
        label="收款二维码 (仅司机)",
    )

    # 添加驾驶证相关字段
    license_number = forms.CharField(required=False, label='驾驶证号')
    license_expiry = forms.DateField(required=False, label='驾驶证有效期', 
                                   widget=forms.DateInput(attrs={'type': 'date'}))
    license_image = forms.ImageField(required=False, label='驾驶证照片')

    class Meta:
        model = CustomUser
        fields = ['avatar', 'phone_number', 'gender', 'age', 'payment_qr_code',
                 'license_number', 'license_expiry', 'license_image']

    def __init__(self, *args, **kwargs):
        super(UserProfileUpdateForm, self).__init__(*args, **kwargs)
        self.fields['phone_number'].label = "手机号"

    def clean_license_number(self):
        license_number = self.cleaned_data.get('license_number')
        if license_number:
            if not license_number.isdigit():
                raise forms.ValidationError("驾驶证号只能包含数字")
            if len(license_number) != 12:
                raise forms.ValidationError("驾驶证号必须是12位数字")
        return license_number

    def clean_license_expiry(self):
        license_expiry = self.cleaned_data.get('license_expiry')
        if license_expiry and license_expiry < date.today():
            raise forms.ValidationError("驾驶证已过期")
        return license_expiry

    def save(self, commit=True):
        user = super().save(commit=False)
        
        # 保存驾驶证信息
        if user.role == 'driver':
            user.license_number = self.cleaned_data.get('license_number')
            user.license_expiry = self.cleaned_data.get('license_expiry')
            user.license_image = self.cleaned_data.get('license_image')
            
            # 如果所有必要信息都已填写，则标记为已认证
            if (user.license_number and user.license_expiry and user.license_image and 
                user.license_expiry > date.today()):
                user.is_verified_driver = True
            else:
                user.is_verified_driver = False

        if commit:
            user.save()
        return user


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['license_plate', 'model', 'capacity', 'description']
        labels = {
            'license_plate': '车牌号',
            'model': '车型 (例如：大众帕萨特、奥迪A6)',
            'capacity': '车辆总座位数 (包括司机)',
            'description': '车辆描述 (例如：颜色、新旧程度、特殊配置等)',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'capacity': forms.NumberInput(attrs={'min': 1, 'max': 20}),
        }

    def clean_license_plate(self):
        license_plate = self.cleaned_data.get('license_plate')
        if not license_plate:
            raise forms.ValidationError("车牌号不能为空。")
        return license_plate.upper()

    def clean_capacity(self):
        capacity = self.cleaned_data.get('capacity')
        if capacity is None or capacity < 1:
            raise forms.ValidationError("车辆总座位数至少为1。")
        return capacity