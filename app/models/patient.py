from app import db
from datetime import datetime

class Patient(db.Model):
    __tablename__ = 'patients'
    
    id          = db.Column(db.Integer, primary_key=True)
    first_name  = db.Column(db.String(80), nullable=False)
    last_name   = db.Column(db.String(80), nullable=False)
    email       = db.Column(db.String(120), unique=True, nullable=True)
    phone       = db.Column(db.String(20), nullable=False)
    notes       = db.Column(db.Text, nullable=True)
    is_deleted  = db.Column(db.Boolean, default=False, index=True) # Para el Soft Delete
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación con el usuario (médico) que lo registró
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"