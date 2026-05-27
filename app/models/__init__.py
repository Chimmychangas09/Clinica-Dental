from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from app.config import config

# Inicializamos las extensiones vacías
db            = SQLAlchemy()
login_manager = LoginManager()
bcrypt        = Bcrypt()
csrf          = CSRFProtect()

def create_app(config_name: str = 'default') -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    # Vincular extensiones a la app
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    # Configuración de redirección de inicio de sesión
    login_manager.login_view             = 'auth.login'
    login_manager.login_message          = 'Por favor inicia sesión.'
    login_manager.login_message_category = 'warning'

    # Registro diferido de Blueprints (los crearemos vacíos por ahora para que no falle)
    from app.blueprints.auth import auth_bp
    from app.blueprints.patients import patients_bp
    from app.blueprints.appointments import appointments_bp
    from app.blueprints.dashboard import dashboard_bp

    app.register_blueprint(auth_bp,         url_prefix='/auth')
    app.register_blueprint(patients_bp,     url_prefix='/patients')
    app.register_blueprint(appointments_bp, url_prefix='/appointments')
    app.register_blueprint(dashboard_bp,    url_prefix='/')

    # Creación automática de tablas y usuario semilla (Seed)
    with app.app_context():
        # Nota: temporalmente comentamos los otros modelos hasta que los crees en el Bloque 2
        from app.models import user 
        db.create_all()
        _seed_admin_user()

    return app

def _seed_admin_user():
    from app.models.user import User
    if not User.query.filter_by(email='admin@dental.com').first():
        admin = User(email='admin@dental.com',
                     first_name='Admin', last_name='Sistema', role='admin')
        admin.set_password('Admin1234!')
        db.session.add(admin)
        db.session.commit()
        print('✅ Admin creado con éxito: admin@dental.com / Admin1234!')