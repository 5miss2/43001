from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    users = db.relationship('User', backref='role', lazy='dynamic')
    
    def __repr__(self):
        return f'<Role {self.name}>'

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256))
    real_name = db.Column(db.String(64))
    phone = db.Column(db.String(20))
    gender = db.Column(db.String(10))
    age = db.Column(db.Integer)
    id_card = db.Column(db.String(50))
    address = db.Column(db.String(255))
    avatar = db.Column(db.String(255))
    bio = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    registrations = db.relationship('Registration', backref='volunteer', lazy='dynamic')
    checkins = db.relationship('CheckIn', backref='volunteer', lazy='dynamic')
    evaluations = db.relationship('Evaluation', backref='volunteer', lazy='dynamic')
    material_receives = db.relationship('MaterialReceive', backref='volunteer', lazy='dynamic')
    duration_records = db.relationship('DurationRecord', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_total_hours(self):
        records = DurationRecord.query.filter_by(user_id=self.id).all()
        return sum(record.hours for record in records)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Activity(db.Model):
    __tablename__ = 'activities'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    location = db.Column(db.String(200))
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    registration_start = db.Column(db.DateTime)
    registration_end = db.Column(db.DateTime)
    max_volunteers = db.Column(db.Integer, default=0)
    min_volunteers = db.Column(db.Integer, default=1)
    required_skills = db.Column(db.Text)
    benefits = db.Column(db.Text)
    contact_person = db.Column(db.String(64))
    contact_phone = db.Column(db.String(20))
    status = db.Column(db.String(20), default='draft')
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    registrations = db.relationship('Registration', backref='activity', lazy='dynamic')
    materials = db.relationship('Material', backref='activity', lazy='dynamic')
    evaluations = db.relationship('Evaluation', backref='activity', lazy='dynamic')
    checkins = db.relationship('CheckIn', backref='activity', lazy='dynamic')
    duration_records = db.relationship('DurationRecord', backref='activity', lazy='dynamic')
    material_receives = db.relationship('MaterialReceive', backref='activity', lazy='dynamic')
    
    def get_registered_count(self):
        return self.registrations.filter(Registration.status != 'cancelled').count()
    
    def is_registration_open(self):
        now = datetime.utcnow()
        if self.registration_start and self.registration_end:
            return self.registration_start <= now <= self.registration_end
        return self.status == 'published'
    
    def __repr__(self):
        return f'<Activity {self.title}>'

class Registration(db.Model):
    __tablename__ = 'registrations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    motivation = db.Column(db.Text)
    skills = db.Column(db.Text)
    availability = db.Column(db.String(255))
    checked_in = db.Column(db.Boolean, default=False)
    checked_out = db.Column(db.Boolean, default=False)
    checkin_time = db.Column(db.DateTime)
    checkout_time = db.Column(db.DateTime)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    review_comment = db.Column(db.Text)
    review_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    checkins = db.relationship('CheckIn', backref='registration', lazy='dynamic')
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'activity_id', name='uix_user_activity'),
    )
    
    def __repr__(self):
        return f'<Registration {self.id}>'

class CheckIn(db.Model):
    __tablename__ = 'checkins'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    registration_id = db.Column(db.Integer, db.ForeignKey('registrations.id'))
    checkin_type = db.Column(db.String(20), default='checkin')
    checkin_time = db.Column(db.DateTime, default=datetime.utcnow)
    checkout_time = db.Column(db.DateTime)
    duration_minutes = db.Column(db.Integer, default=0)
    location = db.Column(db.String(200))
    method = db.Column(db.String(20), default='manual')
    status = db.Column(db.String(20), default='active')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    duration_record = db.relationship('DurationRecord', backref='checkin', uselist=False)
    
    def calculate_duration(self):
        if self.checkout_time and self.checkin_time:
            delta = self.checkout_time - self.checkin_time
            self.duration_minutes = int(delta.total_seconds() / 60)
        return self.duration_minutes
    
    def __repr__(self):
        return f'<CheckIn {self.id}>'

class DurationRecord(db.Model):
    __tablename__ = 'duration_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    checkin_id = db.Column(db.Integer, db.ForeignKey('checkins.id'))
    hours = db.Column(db.Float, default=0)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(255))
    verified = db.Column(db.Boolean, default=False)
    verified_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    verified_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_user_date', 'user_id', 'date'),
    )
    
    def __repr__(self):
        return f'<DurationRecord {self.id}>'

class Material(db.Model):
    __tablename__ = 'materials'
    
    id = db.Column(db.Integer, primary_key=True)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'))
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    description = db.Column(db.Text)
    total_quantity = db.Column(db.Integer, default=0)
    available_quantity = db.Column(db.Integer, default=0)
    unit = db.Column(db.String(20), default='个')
    location = db.Column(db.String(200))
    status = db.Column(db.String(20), default='active')
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    material_receives = db.relationship('MaterialReceive', backref='material', lazy='dynamic')
    
    def __repr__(self):
        return f'<Material {self.name}>'

class MaterialReceive(db.Model):
    __tablename__ = 'material_receives'
    
    id = db.Column(db.Integer, primary_key=True)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'))
    quantity = db.Column(db.Integer, default=1)
    receive_time = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='received')
    return_time = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<MaterialReceive {self.id}>'

class Evaluation(db.Model):
    __tablename__ = 'evaluations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    rating = db.Column(db.Integer, default=5)
    comment = db.Column(db.Text)
    organization_rating = db.Column(db.Integer, default=5)
    environment_rating = db.Column(db.Integer, default=5)
    experience_rating = db.Column(db.Integer, default=5)
    is_anonymous = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'activity_id', name='uix_evaluation_user_activity'),
    )
    
    def get_average_rating(self):
        total = 0
        count = 0
        if self.organization_rating:
            total += self.organization_rating
            count += 1
        if self.environment_rating:
            total += self.environment_rating
            count += 1
        if self.experience_rating:
            total += self.experience_rating
            count += 1
        if count > 0:
            return total / count
        return self.rating
    
    def __repr__(self):
        return f'<Evaluation {self.id}>'

def init_roles():
    roles = [
        {'name': '超级管理员', 'description': '拥有系统所有权限'},
        {'name': '管理员', 'description': '系统管理员，负责系统维护'},
        {'name': '活动组织者', 'description': '发布和管理活动'},
        {'name': '志愿者', 'description': '参与志愿服务'},
    ]
    
    for role_data in roles:
        role = Role.query.filter_by(name=role_data['name']).first()
        if not role:
            role = Role(**role_data)
            db.session.add(role)
    
    db.session.commit()
