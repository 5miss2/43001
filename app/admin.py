from flask_admin.contrib.sqla import ModelView
from flask_login import current_user
from flask import redirect, url_for, request, flash
from wtforms import PasswordField
from werkzeug.security import generate_password_hash
from datetime import datetime
from app import db
from app.models import (
    User, Role, Activity, Registration, 
    CheckIn, DurationRecord, Material, 
    MaterialReceive, Evaluation
)

class AdminModelView(ModelView):
    def is_accessible(self):
        if not current_user.is_authenticated:
            return False
        if not current_user.role:
            return False
        return current_user.role.name in ['超级管理员', '管理员', '活动组织者']
    
    def inaccessible_callback(self, name, **kwargs):
        flash('请先登录以访问管理后台。', 'warning')
        return redirect(url_for('main.login', next=request.url))

class UserView(AdminModelView):
    column_list = ['id', 'username', 'real_name', 'email', 'phone', 'role', 'status', 'created_at']
    column_searchable_list = ['username', 'real_name', 'email', 'phone']
    column_filters = ['role', 'status', 'created_at']
    form_excluded_columns = ['password_hash', 'created_at', 'updated_at']
    form_extra_fields = {
        'password': PasswordField('密码')
    }
    column_labels = {
        'id': 'ID',
        'username': '用户名',
        'real_name': '真实姓名',
        'email': '邮箱',
        'phone': '电话',
        'gender': '性别',
        'age': '年龄',
        'id_card': '身份证号',
        'address': '地址',
        'avatar': '头像',
        'bio': '简介',
        'status': '状态',
        'role': '角色',
        'created_at': '创建时间',
        'updated_at': '更新时间'
    }
    
    def on_model_change(self, form, model, is_created):
        if form.password.data:
            model.password_hash = generate_password_hash(form.password.data)
        if is_created and not model.created_at:
            model.created_at = datetime.utcnow()
        model.updated_at = datetime.utcnow()

class RoleView(AdminModelView):
    column_list = ['id', 'name', 'description', 'created_at']
    form_columns = ['name', 'description']
    column_labels = {
        'id': 'ID',
        'name': '角色名称',
        'description': '描述',
        'created_at': '创建时间'
    }

class ActivityView(AdminModelView):
    column_list = ['id', 'title', 'category', 'location', 'start_time', 'end_time', 'status', 'created_at']
    column_searchable_list = ['title', 'description', 'location', 'contact_person']
    column_filters = ['category', 'status', 'start_time', 'created_at']
    form_excluded_columns = ['created_at', 'updated_at']
    column_labels = {
        'id': 'ID',
        'title': '活动标题',
        'description': '活动描述',
        'category': '活动分类',
        'location': '活动地点',
        'start_time': '开始时间',
        'end_time': '结束时间',
        'registration_start': '报名开始时间',
        'registration_end': '报名结束时间',
        'max_volunteers': '最大人数',
        'min_volunteers': '最小人数',
        'required_skills': '所需技能',
        'benefits': '福利',
        'contact_person': '联系人',
        'contact_phone': '联系电话',
        'status': '状态',
        'created_at': '创建时间',
        'updated_at': '更新时间'
    }
    
    def on_model_change(self, form, model, is_created):
        if is_created and not model.created_at:
            model.created_at = datetime.utcnow()
        model.updated_at = datetime.utcnow()

class RegistrationView(AdminModelView):
    column_list = ['id', 'volunteer', 'activity', 'status', 'checked_in', 'created_at']
    column_searchable_list = ['volunteer.username', 'activity.title', 'motivation', 'skills']
    column_filters = ['status', 'checked_in', 'created_at']
    form_excluded_columns = ['created_at', 'updated_at']
    column_labels = {
        'id': 'ID',
        'volunteer': '志愿者',
        'activity': '活动',
        'status': '状态',
        'motivation': '报名动机',
        'skills': '技能',
        'availability': '可用时间',
        'checked_in': '是否签到',
        'checked_out': '是否签退',
        'checkin_time': '签到时间',
        'checkout_time': '签退时间',
        'reviewer': '审核人',
        'review_comment': '审核意见',
        'review_time': '审核时间',
        'created_at': '创建时间',
        'updated_at': '更新时间'
    }
    
    def on_model_change(self, form, model, is_created):
        if is_created and not model.created_at:
            model.created_at = datetime.utcnow()
        model.updated_at = datetime.utcnow()

class CheckInView(AdminModelView):
    column_list = ['id', 'volunteer', 'activity', 'checkin_type', 'checkin_time', 'duration_minutes', 'status']
    column_searchable_list = ['volunteer.username', 'activity.title', 'location', 'notes']
    column_filters = ['checkin_type', 'status', 'checkin_time']
    form_excluded_columns = ['created_at', 'updated_at']
    column_labels = {
        'id': 'ID',
        'volunteer': '志愿者',
        'activity': '活动',
        'registration': '报名记录',
        'checkin_type': '签到类型',
        'checkin_time': '签到时间',
        'checkout_time': '签退时间',
        'duration_minutes': '时长(分钟)',
        'location': '地点',
        'method': '签到方式',
        'status': '状态',
        'notes': '备注',
        'created_at': '创建时间',
        'updated_at': '更新时间'
    }
    
    def on_model_change(self, form, model, is_created):
        model.calculate_duration()
        if is_created and not model.created_at:
            model.created_at = datetime.utcnow()
        model.updated_at = datetime.utcnow()

class DurationRecordView(AdminModelView):
    column_list = ['id', 'user', 'activity', 'hours', 'date', 'verified', 'created_at']
    column_searchable_list = ['user.username', 'activity.title', 'description']
    column_filters = ['verified', 'date', 'created_at']
    form_excluded_columns = ['created_at']
    column_labels = {
        'id': 'ID',
        'user': '志愿者',
        'activity': '活动',
        'checkin': '签到记录',
        'hours': '时长(小时)',
        'date': '日期',
        'description': '描述',
        'verified': '是否已验证',
        'verified_by': '验证人',
        'verified_time': '验证时间',
        'created_at': '创建时间'
    }

class MaterialView(AdminModelView):
    column_list = ['id', 'name', 'category', 'activity', 'total_quantity', 'available_quantity', 'status']
    column_searchable_list = ['name', 'description', 'location']
    column_filters = ['category', 'status', 'created_at']
    form_excluded_columns = ['created_at', 'updated_at']
    column_labels = {
        'id': 'ID',
        'activity': '关联活动',
        'name': '物资名称',
        'category': '分类',
        'description': '描述',
        'total_quantity': '总数量',
        'available_quantity': '可用数量',
        'unit': '单位',
        'location': '存放位置',
        'status': '状态',
        'created_at': '创建时间',
        'updated_at': '更新时间'
    }
    
    def on_model_change(self, form, model, is_created):
        if is_created and not model.created_at:
            model.created_at = datetime.utcnow()
        model.updated_at = datetime.utcnow()

class MaterialReceiveView(AdminModelView):
    column_list = ['id', 'material', 'volunteer', 'activity', 'quantity', 'receive_time', 'status']
    column_searchable_list = ['material.name', 'volunteer.username', 'notes']
    column_filters = ['status', 'receive_time', 'created_at']
    form_excluded_columns = ['created_at']
    column_labels = {
        'id': 'ID',
        'material': '物资',
        'volunteer': '领取人',
        'activity': '活动',
        'quantity': '数量',
        'receive_time': '领取时间',
        'status': '状态',
        'return_time': '归还时间',
        'notes': '备注',
        'created_at': '创建时间'
    }

class EvaluationView(AdminModelView):
    column_list = ['id', 'volunteer', 'activity', 'rating', 'is_anonymous', 'status', 'created_at']
    column_searchable_list = ['volunteer.username', 'activity.title', 'comment']
    column_filters = ['rating', 'is_anonymous', 'status', 'created_at']
    form_excluded_columns = ['created_at', 'updated_at']
    column_labels = {
        'id': 'ID',
        'volunteer': '志愿者',
        'activity': '活动',
        'rating': '综合评分',
        'comment': '评价内容',
        'organization_rating': '组织评分',
        'environment_rating': '环境评分',
        'experience_rating': '体验评分',
        'is_anonymous': '是否匿名',
        'status': '状态',
        'created_at': '创建时间',
        'updated_at': '更新时间'
    }
    
    def on_model_change(self, form, model, is_created):
        if is_created and not model.created_at:
            model.created_at = datetime.utcnow()
        model.updated_at = datetime.utcnow()

def init_admin(admin_instance):
    admin_instance.add_view(UserView(User, db.session, name='用户管理', category='用户管理'))
    admin_instance.add_view(RoleView(Role, db.session, name='角色管理', category='用户管理'))
    admin_instance.add_view(ActivityView(Activity, db.session, name='活动管理', category='活动管理'))
    admin_instance.add_view(RegistrationView(Registration, db.session, name='报名管理', category='活动管理'))
    admin_instance.add_view(CheckInView(CheckIn, db.session, name='签到管理', category='签到时长'))
    admin_instance.add_view(DurationRecordView(DurationRecord, db.session, name='时长记录', category='签到时长'))
    admin_instance.add_view(MaterialView(Material, db.session, name='物资管理', category='物资管理'))
    admin_instance.add_view(MaterialReceiveView(MaterialReceive, db.session, name='领取记录', category='物资管理'))
    admin_instance.add_view(EvaluationView(Evaluation, db.session, name='评价管理', category='服务评价'))
