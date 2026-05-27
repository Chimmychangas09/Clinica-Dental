from flask import render_template, jsonify, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app.blueprints.appointments import appointments_bp
from app.blueprints.appointments.forms import AppointmentForm
from app.services.appointment_service import AppointmentService
from app.services.notification_service import NotificationService
from app.models.appointment import Appointment
from app.models.patient import Patient
from datetime import datetime, timedelta

@appointments_bp.route('/calendar', methods=['GET'])
@login_required
def calendar_view():
    return render_template('appointments/calendar.html')

@appointments_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = AppointmentForm()
    
    if form.validate_on_submit():
        # Calcular la hora de fin sumando los minutos según el tipo de tratamiento elegido
        minutes_to_add = int(form.treatment_type.data)
        end_time = form.start_time.data + timedelta(minutes=minutes_to_add)
        
        try:
            # 1. Crear la cita en la base de datos
            new_appt = AppointmentService.create_appointment(
                title=form.title.data,
                start_time=form.start_time.data,
                end_time=end_time,
                patient_id=int(form.patient_id.data),
                user_id=current_user.id,
                notes=form.notes.data
            )
            
            # 2. DISPARAR WHATSAPP AUTOMÁTICO (Simulado o real)
            NotificationService.send_appointment_confirmation(new_appt)
            
            flash('Cita agendada con éxito. Se ha enviado una notificación al paciente.', 'success')
            return redirect(url_for('appointments.calendar_view'))
            
        except ValueError as e:
            flash(str(e), 'danger')
            
    return render_template('appointments/create.html', form=form)

@appointments_bp.route('/api/events', methods=['GET'])
@login_required
def get_events_json():
    start_str = request.args.get('start')
    end_str = request.args.get('end')
    start = datetime.fromisoformat(start_str.replace('Z', ''))
    end = datetime.fromisoformat(end_str.replace('Z', ''))
    
    appointments = AppointmentService.get_appointments_in_range(start, end)
    events = [appt.to_calendar_event() for appt in appointments]
    return jsonify(events)

@appointments_bp.route('/api/events/<int:id>/move', methods=['POST'])
@login_required
def move_event_api(id):
    data = request.get_json() or {}
    try:
        start = datetime.fromisoformat(data['start'].replace('Z', ''))
        end = datetime.fromisoformat(data['end'].replace('Z', ''))
        AppointmentService.update_appointment_time(id, start, end)
        return jsonify({'status': 'success', 'message': 'Cita reajustada.'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400