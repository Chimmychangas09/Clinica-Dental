from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.blueprints.patients import patients_bp
from app.blueprints.patients.forms import PatientForm
from app.services.patient_service import PatientService
from app.models.patient import Patient

@patients_bp.route('/', methods=['GET'])
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    pagination = PatientService.get_paginated_patients(page=page, search_query=search)
    return render_template('patients/index.html', pagination=pagination, search=search)

@patients_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = PatientForm()
    if form.validate_on_submit():
        PatientService.create_patient(
            first_name=form.first_name.data, last_name=form.last_name.data,
            phone=form.phone.data, email=form.email.data,
            notes=form.notes.data, user_id=current_user.id
        )
        flash('Paciente registrado con éxito.', 'success')
        return redirect(url_for('patients.index'))
    return render_template('patients/create.html', form=form, title="Registrar Paciente")

@patients_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    patient = Patient.query.filter_by(id=id, is_deleted=False).first_or_404()
    form = PatientForm(obj=patient)
    if form.validate_on_submit():
        data = {
            'first_name': form.first_name.data, 'last_name': form.last_name.data,
            'phone': form.phone.data, 'email': form.email.data, 'notes': form.notes.data
        }
        PatientService.update_patient(id, data)
        flash('Datos del paciente actualizados.', 'success')
        return redirect(url_for('patients.index'))
    return render_template('patients/create.html', form=form, title="Editar Paciente")

@patients_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    PatientService.soft_delete_patient(id)
    flash('Paciente eliminado del sistema.', 'info')
    return redirect(url_for('patients.index'))

@patients_bp.route('/api/search', methods=['GET'])
@login_required
def search_patients_api():
    """Endpoint asíncrono para buscar pacientes mientras se escribe en la agenda"""
    query = request.args.get('q', '', type=str)
    if len(query) < 2:
        return jsonify([]) # No busca si son menos de 2 letras
        
    search_filter = f"%{query}%"
    patients = Patient.query.filter(
        Patient.is_deleted == False,
        (Patient.first_name.like(search_filter)) | (Patient.last_name.like(search_filter))
    ).limit(5).all()
    
    results = [{'id': p.id, 'full_name': p.full_name, 'phone': p.phone} for p in patients]
    return jsonify(results)
