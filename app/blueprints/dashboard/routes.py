from flask import render_template, flash, redirect, url_for
from flask_login import login_required
from app.blueprints.dashboard import dashboard_bp
from app.models.patient import Patient
from app.models.appointment import Appointment
from datetime import datetime, time
from app.services.notification_service import NotificationService

@dashboard_bp.route('/')
@login_required
def index():
    # Rango de tiempo para el día de hoy
    today = datetime.utcnow().date()
    start_of_today = datetime.combine(today, time.min)
    end_of_today = datetime.combine(today, time.max)

    # 1. Métricas analíticas
    metrics = {
        'total_patients': Patient.query.filter_by(is_deleted=False).count(),
        'today_appointments': Appointment.query.filter(
            Appointment.start_time >= start_of_today,
            Appointment.start_time <= end_of_today,
            Appointment.status == 'scheduled'
        ).count(),
        'completed_appointments': Appointment.query.filter_by(status='completed').count(),
        'canceled_appointments':  Appointment.query.filter_by(status='canceled').count()
    }
    
    # 2. Consultar las citas reales de hoy para la interfaz
    today_appointments = Appointment.query.filter(
        Appointment.start_time >= start_of_today,
        Appointment.start_time <= end_of_today
    ).order_by(Appointment.start_time.asc()).all()
    
    # Pasamos todo al frontend limpio
    return render_template(
        'dashboard/index.html', 
        metrics=metrics, 
        today_appointments=today_appointments, # <-- Esto evita el error 500
        datetime_today=today.strftime('%d/%m/%Y')
    )

@dashboard_bp.route('/admin/send-reminders', methods=['POST'])
@login_required
def trigger_reminders():
    """Ruta para gatillar manualmente el envío de recordatorios de las citas de mañana"""
    enviados = NotificationService.send_pending_reminders()
    flash(f"Proceso completado con éxito. Se enviaron {enviados} recordatorios para el día de mañana.", "info")
    return redirect(url_for('dashboard.index'))