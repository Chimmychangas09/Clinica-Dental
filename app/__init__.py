from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from flask_apscheduler import APScheduler

# 1. IMPORTAMOS DIRECTAMENTE EL OBJETO CONFIG DESDE TU ARCHIVO
from app.config import config  

# Inicializamos las extensiones vacías
db            = SQLAlchemy()
login_manager = LoginManager()
bcrypt        = Bcrypt()
csrf          = CSRFProtect()
scheduler     = APScheduler()

def create_app(config_name=None):
    app = Flask(__name__)
    
    # 2. CARGAMOS LA CONFIGURACIÓN USANDO EL OBJETO DIRECTO
    # Si run.py te pasa 'development', cargamos esa. Si no, usamos 'default'.
    if config_name is None:
        config_name = 'default'
    
    app.config.from_object(config[config_name])

    # Inicializar componentes de la base de datos y seguridad
    db.init_app(app)
    login_manager.init_app(app)
    
    # 🌟 CORRECCIÓN: Le indicamos a Flask-Login cuál es la ruta oficial de inicio de sesión.
    # Si el usuario no está logueado, lo redirige suavemente aquí en lugar de tirar un error 401.
    login_manager.login_view = 'auth.login'  
    
    bcrypt.init_app(app)
    csrf.init_app(app)
    
    # Configurar e inicializar el Scheduler automático (Evitamos encenderlo si estamos en pruebas)
    app.config['SCHEDULER_API_ENABLED'] = False
    if not app.config.get('TESTING'):
        scheduler.init_app(app)
        scheduler.start()

    # Registrar los Blueprints
    from app.blueprints.auth import auth_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.patients import patients_bp
    from app.blueprints.appointments import appointments_bp

    app.register_blueprint(auth_bp, url_prefix='/auth') 
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(patients_bp, url_prefix='/patients')
    app.register_blueprint(appointments_bp, url_prefix='/appointments')

    # Inicialización de Base de Datos y Semilla
    with app.app_context():
        db.create_all()         
        _seed_admin_user()      

    # TAREA AUTOMÁTICA DIARIA
    @scheduler.task('cron', id='daily_whatsapp_reminders', hour=9, minute=0)
    def scheduled_reminders():
        with app.app_context():
            from app.services.notification_service import NotificationService
            print("⏰ [SCHEDULER] Iniciando envío automático diario de WhatsApp...")
            enviados = NotificationService.send_pending_reminders()
            print(f"⏰ [SCHEDULER] Tarea completada. {enviados} recordatorios enviados.")

    return app

def _seed_admin_user():
    from app.models.user import User
    try:
        if not User.query.filter_by(email='admin@dental.com').first():
            admin = User(
                email='admin@dental.com',
                first_name='Admin', 
                last_name='Sistema', 
                role='admin'
            )
            admin.set_password('Admin1234!')
            db.session.add(admin)
            db.session.commit()
            print('✅ Admin creado con éxito: admin@dental.com / Admin1234!')
    except Exception as e:
        db.session.rollback()
        print(f'⚠️ No se pudo verificar/crear el usuario semilla: {e}')