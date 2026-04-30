from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_admin import Admin
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
admin = Admin(name='志愿者招募管理系统', template_mode='bootstrap3')

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login'
    login_manager.login_message = '请先登录以访问此页面。'
    
    with app.app_context():
        from app import models
        from app.admin import init_admin
        init_admin(admin)
        admin.init_app(app)
        
        from app.routes import main as main_blueprint
        app.register_blueprint(main_blueprint)
    
    return app

from app.models import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
