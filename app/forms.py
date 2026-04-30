from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名'),
        Length(min=2, max=80, message='用户名长度应在2-80个字符之间')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='请输入密码')
    ])
    remember = BooleanField('记住我')
    submit = SubmitField('登录')

class RegistrationForm(FlaskForm):
    username = StringField('用户名', validators=[
        DataRequired(message='请输入用户名'),
        Length(min=2, max=80, message='用户名长度应在2-80个字符之间')
    ])
    email = StringField('邮箱', validators=[
        DataRequired(message='请输入邮箱地址'),
        Email(message='请输入有效的邮箱地址')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='请输入密码'),
        Length(min=6, message='密码至少需要6个字符')
    ])
    confirm_password = PasswordField('确认密码', validators=[
        DataRequired(message='请再次输入密码'),
        EqualTo('password', message='两次输入的密码不一致')
    ])
    real_name = StringField('真实姓名', validators=[
        Optional(),
        Length(max=64, message='姓名长度不能超过64个字符')
    ])
    phone = StringField('联系电话', validators=[
        Optional(),
        Length(max=20, message='电话号码长度不能超过20个字符')
    ])
    submit = SubmitField('注册')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('该用户名已被注册，请选择其他用户名')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('该邮箱已被注册，请使用其他邮箱')

class ActivityRegistrationForm(FlaskForm):
    motivation = TextAreaField('报名动机', validators=[
        Optional(),
        Length(max=1000, message='报名动机不能超过1000个字符')
    ])
    skills = TextAreaField('相关技能', validators=[
        Optional(),
        Length(max=500, message='技能描述不能超过500个字符')
    ])
    availability = StringField('可用时间', validators=[
        Optional(),
        Length(max=255, message='可用时间描述不能超过255个字符')
    ])
    submit = SubmitField('确认报名')
