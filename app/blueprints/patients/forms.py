from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional

class PatientForm(FlaskForm):
    first_name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=80)])
    last_name  = StringField('Apellido', validators=[DataRequired(), Length(min=2, max=80)])
    email      = StringField('Correo Electrónico (Opcional)', validators=[Optional(), Email(), Length(max=120)])
    phone      = StringField('Teléfono Celular', validators=[DataRequired(), Length(min=7, max=20)])
    notes      = TextAreaField('Historial / Notas Médicas', validators=[Optional()])
    submit     = SubmitField('Guardar Paciente')