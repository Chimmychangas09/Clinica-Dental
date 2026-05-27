from flask import Blueprint
auth_bp = Blueprint('auth', __name__)
# Las rutas se agregarán en el Bloque 2
from app.blueprints.auth import routes