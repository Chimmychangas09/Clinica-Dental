import os
from app import create_app

# 1. Detectamos automáticamente el entorno. Si internet no dice nada, por defecto usa 'production'
env = os.environ.get('FLASK_ENV', 'production')
app = create_app(env)

if __name__ == '__main__':
    # 2. Esto SOLO se ejecutará en tu computadora local cuando uses "python run.py"
    # El host '0.0.0.0' está excelente porque permite que pruebes la app desde tu celular en la misma red Wi-Fi
    app.run(debug=True, host='0.0.0.0', port=5000)