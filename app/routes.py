from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from app import db
from app.models import User, Activity, Registration, CheckIn, DurationRecord, Material, Evaluation

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('admin.index'))
    return render_template('index.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            if user.status != 'active':
                flash('账户已被禁用，请联系管理员。', 'danger')
                return redirect(url_for('main.login'))
            
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            flash('登录成功！欢迎回来，{}.'.format(user.real_name or user.username), 'success')
            return redirect(next_page or url_for('admin.index'))
        else:
            flash('用户名或密码错误。', 'danger')
    
    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('您已成功退出登录。', 'info')
    return redirect(url_for('main.index'))

@main.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('admin.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        real_name = request.form.get('real_name')
        phone = request.form.get('phone')
        
        if password != confirm_password:
            flash('两次输入的密码不一致。', 'danger')
            return redirect(url_for('main.register'))
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在。', 'danger')
            return redirect(url_for('main.register'))
        
        if User.query.filter_by(email=email).first():
            flash('邮箱已被注册。', 'danger')
            return redirect(url_for('main.register'))
        
        from app.models import Role
        volunteer_role = Role.query.filter_by(name='志愿者').first()
        
        user = User(
            username=username,
            email=email,
            real_name=real_name,
            phone=phone,
            role_id=volunteer_role.id if volunteer_role else None
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        flash('注册成功！请登录。', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('register.html')

@main.route('/dashboard')
@login_required
def dashboard():
    stats = {
        'total_activities': Activity.query.count(),
        'active_activities': Activity.query.filter(Activity.status == 'published').count(),
        'my_registrations': Registration.query.filter_by(user_id=current_user.id).count(),
        'my_checkins': CheckIn.query.filter_by(user_id=current_user.id).count(),
    }
    
    recent_activities = Activity.query.filter(
        Activity.status == 'published'
    ).order_by(Activity.created_at.desc()).limit(5).all()
    
    my_registrations = Registration.query.filter_by(
        user_id=current_user.id
    ).order_by(Registration.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                         stats=stats, 
                         recent_activities=recent_activities,
                         my_registrations=my_registrations)

@main.route('/activities')
@login_required
def activities():
    page = request.args.get('page', 1, type=int)
    pagination = Activity.query.filter(
        Activity.status == 'published'
    ).order_by(Activity.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template('activities.html', 
                         activities=pagination.items, 
                         pagination=pagination)

@main.route('/activities/<int:activity_id>')
@login_required
def activity_detail(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    registration = Registration.query.filter_by(
        user_id=current_user.id, 
        activity_id=activity_id
    ).first()
    return render_template('activity_detail.html', 
                         activity=activity, 
                         registration=registration)

@main.route('/activities/<int:activity_id>/register', methods=['POST'])
@login_required
def register_activity(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    
    existing = Registration.query.filter_by(
        user_id=current_user.id, 
        activity_id=activity_id
    ).first()
    
    if existing:
        flash('您已经报名过此活动。', 'warning')
        return redirect(url_for('main.activity_detail', activity_id=activity_id))
    
    if activity.get_registered_count() >= activity.max_volunteers > 0:
        flash('活动报名人数已满。', 'danger')
        return redirect(url_for('main.activity_detail', activity_id=activity_id))
    
    if not activity.is_registration_open():
        flash('活动报名已截止或未开始。', 'danger')
        return redirect(url_for('main.activity_detail', activity_id=activity_id))
    
    registration = Registration(
        user_id=current_user.id,
        activity_id=activity_id,
        motivation=request.form.get('motivation', ''),
        skills=request.form.get('skills', ''),
        availability=request.form.get('availability', '')
    )
    
    db.session.add(registration)
    db.session.commit()
    
    flash('报名成功！请等待审核。', 'success')
    return redirect(url_for('main.activity_detail', activity_id=activity_id))

@main.route('/my-registrations')
@login_required
def my_registrations():
    page = request.args.get('page', 1, type=int)
    pagination = Registration.query.filter_by(
        user_id=current_user.id
    ).order_by(Registration.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template('my_registrations.html', 
                         registrations=pagination.items, 
                         pagination=pagination)

@main.route('/my-checkins')
@login_required
def my_checkins():
    page = request.args.get('page', 1, type=int)
    pagination = CheckIn.query.filter_by(
        user_id=current_user.id
    ).order_by(CheckIn.checkin_time.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    total_hours = db.session.query(db.func.sum(DurationRecord.hours)).filter(
        DurationRecord.user_id == current_user.id,
        DurationRecord.verified == True
    ).scalar() or 0
    
    return render_template('my_checkins.html', 
                         checkins=pagination.items, 
                         pagination=pagination,
                         total_hours=total_hours)

@main.route('/my-evaluations')
@login_required
def my_evaluations():
    page = request.args.get('page', 1, type=int)
    pagination = Evaluation.query.filter_by(
        user_id=current_user.id
    ).order_by(Evaluation.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template('my_evaluations.html', 
                         evaluations=pagination.items, 
                         pagination=pagination)
