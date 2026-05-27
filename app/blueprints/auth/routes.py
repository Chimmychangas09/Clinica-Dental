from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.blueprints.auth import auth_bp
from app.blueprints.auth.forms import LoginForm, RegisterForm
from app.models.user import User

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Si el usuario ya está logueado, lo mandamos directo al dashboard
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        # Validamos que el usuario exista y la contraseña sea correcta
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Esta cuenta ha sido deshabilitada por el administrador.', 'danger')
                return redirect(url_for('auth.login'))
                
            login_user(user, remember=form.remember.data)
            
            # Si venía de intentar entrar a una ruta protegida (next), lo redirigimos allá
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        else:
            flash('Correo electrónico o contraseña incorrectos.', 'danger')
            
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    # Seguridad de Roles: Solo el administrador del sistema puede registrar nuevo personal
    if not current_user.is_admin():
        flash('Acceso denegado. Solo administradores pueden registrar personal.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    form = RegisterForm()
    if form.validate_on_submit():
        new_user = User(
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            role='staff' # Por defecto son personal médico
        )
        new_user.set_password(form.password.data)
        db.session.add(new_user)
        db.session.commit()
        
        flash(f'Personal {new_user.full_name} registrado exitosamente.', 'success')
        return redirect(url_for('dashboard.index'))
        
    return render_template('auth/register.html', form=form)