import os
from datetime import datetime

class NotificationService:
    @staticmethod
    def _get_client():
        """Inicializa Twilio solo si las credenciales existen, de lo contrario trabaja en modo simulado"""
        account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        
        if account_sid and auth_token:
            from twilio.rest import Client
            return Client(account_sid, auth_token)
        return None

    @classmethod
    def send_whatsapp(cls, to_number: str, message_body: str) -> bool:
        """Envía un mensaje usando Twilio o lo simula en la consola de comandos"""
        client = cls._get_client()
        from_whatsapp = os.environ.get('TWILIO_WHATSAPP_FROM', 'whatsapp:+14155238886') # Número sandbox por defecto
        
        # Limpiar el formato del número del paciente (asegurar que empiece con +)
        if not to_number.startswith('+'):
            to_number = f"+{to_number.strip()}"

        if client:
            try:
                client.messages.create(
                    from_=from_whatsapp,
                    body=message_body,
                    to=f"whatsapp:{to_number}"
                )
                print(f" [TWILIO SUCCESS] Mensaje enviado real a whatsapp:{to_number}")
                return True
            except Exception as e:
                print(f" [TWILIO ERROR] Falló el envío real: {str(e)}")
                return False
        else:
            # --- MODO SIMULADO (Imprime en tu terminal de VSCode) ---
            print("\n" + "="*60)
            print(" [SIMULACIÓN WHATSAPP] Notificación Saliente")
            print(f" Para: whatsapp:{to_number}")
            print(f" Fecha/Hora Envío: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("-"*60)
            print(message_body)
            print("="*60 + "\n")
            return True

    @classmethod
    def send_appointment_confirmation(cls, appointment) -> bool:
        """Formatea el mensaje estético de confirmación inmediata"""
        fecha = appointment.start_time.strftime('%d/%m/%Y')
        hora = appointment.start_time.strftime('%H:%M')
        
        body = (
            f"Hola {appointment.patient.first_name}, ¡tu cita ha sido agendada con éxito! 🦷\n\n"
            f"📅 Fecha: {fecha}\n"
            f"⏰ Hora: {hora} hrs\n"
            f"👨‍⚕️ Atendido por: Dr(a). {appointment.user.last_name}\n\n"
            f"Por favor, llega 10 minutos antes. Si necesitas reprogramar, infórmanos con anticipación."
        )
        return cls.send_whatsapp(appointment.patient.phone, body)
    
    @classmethod
    def send_pending_reminders(cls) -> int:
        """Busca todas las citas agendadas para el día de mañana y les envía un recordatorio masivo"""
        from app.models.appointment import Appointment
        
        # Calcular el rango exacto de las 24 horas del día de mañana
        tomorrow = datetime.utcnow().date() + timedelta(days=1)
        start_of_tomorrow = datetime.combine(tomorrow, datetime.min.time())
        end_of_tomorrow = datetime.combine(tomorrow, datetime.max.time())
        
        # Filtrar citas activas de mañana
        appointments = Appointment.query.filter(
            Appointment.start_time >= start_of_tomorrow,
            Appointment.start_time <= end_of_tomorrow,
            Appointment.status == 'scheduled'
        ).all()
        
        count = 0
        for appt in appointments:
            fecha = appt.start_time.strftime('%d/%m/%Y')
            hora = appt.start_time.strftime('%H:%M')
            
            body = (
                f"Recordatorio de Cita Médica 🦷\n\n"
                f"Hola {appt.patient.first_name}, te recordamos que mañana {fecha} tienes una cita programada:\n"
                f"⏰ Hora: {hora} hrs\n"
                f"📝 Motivo: {appt.title}\n\n"
                f"Si por algún motivo no puedes asistir, por favor responde a este mensaje para reagendar."
            )
            if cls.send_whatsapp(appt.patient.phone, body):
                count += 1
                
        return count