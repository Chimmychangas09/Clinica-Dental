from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.models.user import User

class LoginForm(FlaskForm):
    email    = StringField('Correo Electrónico', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember = BooleanField('Recordarme')
    submit   = SubmitField('Iniciar Sesión')

class RegisterForm(FlaskForm):
    email      = StringField('Correo Electrónico', validators=[DataRequired(), Email(), Length(max=120)])
    first_name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=80)])
    last_name  = StringField('Apellido', validators=[DataRequired(), Length(min=2, max=80)])
    password   = PasswordField('Contraseña', validators=[
        DataRequired(), 
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres.')
    ])
    confirm_password = PasswordField('Confirmar Contraseña', validators=[
        DataRequired(), 
        EqualTo('password', message='Las contraseñas deben coincidir.')
    ])
    submit = SubmitField('Registrar Personal')

    # Validación personalizada para evitar correos duplicados
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Este correo ya está registrado en el sistema.')