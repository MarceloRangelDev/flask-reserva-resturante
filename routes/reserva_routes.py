from flask import Blueprint
from flask_wtf.csrf import csrf
from auth import token_required
from controllers.reserva_controller import ReservaController

reservas_bp = Blueprint('reservas', __name__, url_prefix='/reservas')

@reservas_bp.route('/', methods=['GET'])
@token_required
def index():
    return ReservaController.index()

@reservas_bp.route('/create', methods=['GET', 'POST'])
@token_required
@csrf.protect
def create():
    return ReservaController.create()

@reservas_bp.route('/edit/<string:id>', methods=['GET', 'POST'])
@token_required
@csrf.protect
def edit(id):
    return ReservaController.edit(id)

@reservas_bp.route('/cancel/<string:id>', methods=['POST'])
@token_required
@csrf.protect
def cancel(id):
    return ReservaController.cancel(id)

@reservas_bp.route('/finish/<string:id>', methods=['POST'])
@token_required
@csrf.protect
def finish(id):
    return ReservaController.finish(id)

@reservas_bp.route('/view/<string:id>', methods=['GET'])
@token_required
def view(id):
    return ReservaController.view(id)

@reservas_bp.route('/api/mesas/<string:restaurante_id>', methods=['GET'])
@token_required
def api_mesas(restaurante_id):
    return ReservaController.api_mesas(restaurante_id)

@reservas_bp.route('/api/availability', methods=['GET'])
@token_required
def api_availability():
    return ReservaController.api_availability()