from app import create_app, db
from app.models import User, Role, Activity, Registration, CheckIn, Material, Evaluation

app = create_app('development')

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db, 
        'User': User, 
        'Role': Role,
        'Activity': Activity,
        'Registration': Registration,
        'CheckIn': CheckIn,
        'Material': Material,
        'Evaluation': Evaluation
    }

@app.cli.command()
def initdb():
    db.create_all()
    from app.models import init_roles
    init_roles()
    print('数据库初始化完成！')

@app.cli.command()
def create_admin():
    from app.models import User, Role
    admin_role = Role.query.filter_by(name='管理员').first()
    if not admin_role:
        admin_role = Role(name='管理员', description='系统管理员')
        db.session.add(admin_role)
        db.session.commit()
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            real_name='系统管理员',
            phone='13800138000',
            role_id=admin_role.id
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print('管理员账号创建成功！')
        print('用户名: admin')
        print('密码: admin123')
    else:
        print('管理员账号已存在！')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
