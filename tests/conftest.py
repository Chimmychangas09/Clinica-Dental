import pytest
from app import create_app, db
from app.models.user import User

@pytest.fixture
def app():
    """Configura la aplicación en modo testing con una base de datos limpia en memoria"""
    app = create_app('testing')
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", # Base de datos ultra rápida volatíl
        "WTF_CSRF_ENABLED": False # Desactivamos CSRF solo en pruebas para poder mandar datos directo
    })

    with app.app_context():
        db.create_all()
        # Creamos un usuario médico de prueba
        user = User(email="test@dental.com", first_name="Doctor", last_name="Prueba", role="doctor")
        user.set_password("ValidPassword123!")
        db.session.add(user)
        db.session.commit()
        
    yield app

    with app.app_context():
        db.drop_all()

@pytest.fixture
def client(app):
    """Un cliente web ficticio para hacer peticiones HTTP (GET/POST)"""
    return app.test_client()

@pytest.fixture
def auth_client(client):
    """Un cliente simulado que ya inicia sesión automáticamente antes de cada prueba"""
    client.post('/auth/login', data={
        'email': 'test@dental.com',
        'password': 'ValidPassword123!'
    }, follow_redirects=True)
    return client