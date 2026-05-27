from app import db
from app.models.appointment import Appointment
from datetime import datetime

class AppointmentService:
    @staticmethod
    def get_appointments_in_range(start: datetime, end: datetime) -> list:
        """Busca todas las citas dentro de un rango de fechas (útil para el calendario mensual/semanal)"""
        return Appointment.query.filter(
            Appointment.start_time >= start,
            Appointment.end_time <= end
        ).all()

    @staticmethod
    def create_appointment(title: str, start_time: datetime, end_time: datetime, patient_id: int, user_id: int, notes: str = None) -> Appointment:
        # Validación de negocio: Evitar que el fin de la cita sea antes del inicio
        if end_time <= start_time:
            raise ValueError("La hora de finalización debe ser posterior a la de inicio.")

        appointment = Appointment(
            title=title, start_time=start_time, end_time=end_time,
            patient_id=patient_id, user_id=user_id, notes=notes
        )
        db.session.add(appointment)
        db.session.commit()
        return appointment

    @staticmethod
    def update_appointment_time(appointment_id: int, new_start: datetime, new_end: datetime) -> Appointment:
        """Permite actualizar las horas de la cita rápidamente (Soporte para Drag & Drop)"""
        appointment = Appointment.query.get_or_404(appointment_id)
        if new_end <= new_start:
            raise ValueError("La hora de finalización debe ser posterior a la de inicio.")
            
        appointment.start_time = new_start
        appointment.end_time = new_end
        db.session.commit()
        return appointment

    @staticmethod
    def change_status(appointment_id: int, new_status: str) -> Appointment:
        """Cambia el estado de la cita: scheduled, completed, canceled"""
        appointment = Appointment.query.get_or_404(appointment_id)
        if new_status in ['scheduled', 'completed', 'canceled']:
            appointment.status = new_status
            db.session.commit()
        return appointment