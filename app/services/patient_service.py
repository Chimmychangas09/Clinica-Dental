from app import db
from app.models.patient import Patient
from sqlalchemy import or_

class PatientService:
    @staticmethod
    def get_paginated_patients(page: int = 1, per_page: int = 10, search_query: str = None):
        """Retorna pacientes activos aplicando paginación y filtros de búsqueda"""
        query = Patient.query.filter_by(is_deleted=False)
        
        if search_query:
            search_filter = f"%{search_query}%"
            query = query.filter(
                or_(
                    Patient.first_name.like(search_filter),
                    Patient.last_name.like(search_filter),
                    Patient.phone.like(search_filter)
                )
            )
        
        # Ordenamos los últimos registrados primero
        return query.order_by(Patient.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def create_patient(first_name: str, last_name: str, phone: str, email: str, notes: str, user_id: int) -> Patient:
        patient = Patient(
            first_name=first_name, last_name=last_name,
            phone=phone, email=email or None, notes=notes, user_id=user_id
        )
        db.session.add(patient)
        db.session.commit()
        return patient

    @staticmethod
    def update_patient(patient_id: int, data: dict) -> Patient:
        patient = Patient.query.filter_by(id=patient_id, is_deleted=False).first_or_404()
        patient.first_name = data.get('first_name', patient.first_name)
        patient.last_name  = data.get('last_name', patient.last_name)
        patient.phone      = data.get('phone', patient.phone)
        patient.email      = data.get('email', patient.email) or None
        patient.notes      = data.get('notes', patient.notes)
        db.session.commit()
        return patient

    @staticmethod
    def soft_delete_patient(patient_id: int):
        """Oculta al paciente del sistema sin romper la integridad de sus citas pasadas"""
        patient = Patient.query.get_or_404(patient_id)
        patient.is_deleted = True
        db.session.commit()