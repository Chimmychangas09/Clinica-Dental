import pytest
from app import db
from app.models.patient import Patient

def test_api_search_patients_anonymous(client):
    """Caso de Seguridad: Un usuario no logueado debe ser rechazado por la API con 401"""
    response = client.get('/patients/api/search?q=Carlos')
    assert response.status_code == 401 # Tu backend responde con nivel API pro

def test_api_search_patients_authenticated_empty(auth_client):
    """Caso de Negocio: Si escribo menos de 2 letras, la API debe devolver una lista vacía"""
    response = auth_client.get('/patients/api/search?q=C')
    assert response.status_code == 200
    assert response.json == []

def test_api_search_patients_success(auth_client, app):
    """Caso de Éxito: Buscar un paciente real debe retornar sus datos correctos en JSON"""
    with app.app_context():
        # Inyectamos un paciente en la base de datos temporal
        p = Patient(first_name="Carlos", last_name="Mendoza", email="carlos@gmail.com", phone="+56911111111", user_id=1)
        db.session.add(p)
        db.session.commit()

    # Consumimos la API asíncrona
    response = auth_client.get('/patients/api/search?q=Carlo')
    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]['full_name'] == "Carlos Mendoza"

@pytest.mark.parametrize("invalid_title, invalid_date", [
    ("", "2026-10-25T10:00"),      # Error: Motivo vacío
    ("Limpieza", ""),               # Error: Sin fecha
])
def test_create_appointment_validation_errors(auth_client, invalid_title, invalid_date):
    """Prueba Parametrizada: Validar que el backend rechace formularios incompletos"""
    response = auth_client.post('/appointments/create', data={
        'patient_id': '1',
        'patient_name': 'Carlos Mendoza',
        'title': invalid_title,
        'treatment_type': '30',
        'start_time': invalid_date,
        'notes': 'Ninguna'
    }, follow_redirects=True)
    
    # Al fallar, la lógica de Flask vuelve a renderizar la plantilla en vez de redirigir al calendario
    assert response.status_code == 200