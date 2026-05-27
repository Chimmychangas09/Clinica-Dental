from app import db
from datetime import datetime

class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(100), nullable=False) # Ej: "Limpieza - Juan"
    start_time  = db.Column(db.DateTime, nullable=False, index=True)
    end_time    = db.Column(db.DateTime, nullable=False)
    status      = db.Column(db.String(20), default='scheduled') # scheduled, completed, canceled
    notes       = db.Column(db.Text, nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Llaves foráneas (Relaciones)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    patient_id  = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)

    # Relaciones inversas directas para consultas rápidas
    user    = db.relationship('User', backref=db.backref('appointments', lazy='dynamic'))
    patient = db.relationship('Patient', backref=db.backref('appointments', lazy='dynamic'))

    def to_calendar_event(self) -> dict:
        """Serializa el objeto para que FullCalendar.js lo entienda en el frontend"""
        color_map = {
            'scheduled': '#185FA5', # Azul
            'completed': '#3B6D11', # Verde
            'canceled':  '#E63946'  # Rojo (Corregido aquí)
        }
        return {
            'id': self.id,
            'title': self.title,
            'start': self.start_time.isoformat(),
            'end': self.end_time.isoformat(),
            'notes': self.notes or '',
            'status': self.status,
            'patient_id': self.patient_id,
            'backgroundColor': color_map.get(self.status, '#185FA5')
        }