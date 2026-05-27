from flask_wtf import FlaskForm
from wtforms import StringField, DateTimeLocalField, TextAreaField, SelectField, HiddenField, SubmitField
from wtforms.validators import DataRequired, Optional

class AppointmentForm(FlaskForm):
    # Guardamos el ID de forma oculta tras el autocompletado interactivo
    patient_id = HiddenField('Patient ID', validators=[DataRequired(message="Debe seleccionar un paciente válido de la lista.")])
    patient_name = StringField('Buscar Paciente *', validators=[DataRequired(message="Escriba el nombre de un paciente.")])
    
    title = StringField('Motivo de la Cita / Tratamiento *', validators=[DataRequired()])
    
    # Select para calcular dinámicamente la duración en la UI
    treatment_type = SelectField('Tipo de Procedimiento', choices=[
        ('30', 'Diagnóstico / Limpieza (30 min)'),
        ('45', 'Restauración / Resina (45 min)'),
        ('60', 'Endodoncia / Extracción (60 min)'),
        ('120', 'Cirugía Compleja (120 min)')
    ], default='30')
    
    start_time = DateTimeLocalField('Fecha y Hora de Inicio *', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    notes = TextAreaField('Indicaciones Especiales', validators=[Optional()])
    submit = SubmitField('Confirmar y Agendar Cita')