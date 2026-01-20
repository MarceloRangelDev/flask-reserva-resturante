from flask import Blueprint
# from flask_wtf.csrf import csrf
from auth import token_required
from controllers.reserva_controller import ReservaController

reservas_bps = Blueprint('reservas', __name__, url_prefix='/reservas')

@reservas_bps.route('/', methods=['GET'])
@token_required
def index():
    return ReservaController.index()

@reservas_bps.route('/create', methods=['GET', 'POST'])
@token_required
# @csrf.protect
def create():
    return ReservaController.create()

@reservas_bps.route('/edit/<string:id>', methods=['GET', 'POST'])
@token_required
# @csrf.protect
def edit(id):
    return ReservaController.edit(id)

@reservas_bps.route('/cancel/<string:id>', methods=['POST'])
@token_required
# @csrf.protect
def cancel(id):
    return ReservaController.cancel(id)

@reservas_bps.route('/finish/<string:id>', methods=['POST'])
@token_required
# @csrf.protect
def finish(id):
    return ReservaController.finish(id)

@reservas_bps.route('/view/<string:id>', methods=['GET'])
@token_required
def view(id):
    return ReservaController.view(id)

@reservas_bps.route('/api/mesas/<string:restaurante_id>', methods=['GET'])
@token_required
def api_mesas(restaurante_id):
    return ReservaController.api_mesas(restaurante_id)

@reservas_bps.route('/api/availability', methods=['GET'])
@token_required
def api_availability():
    return ReservaController.api_availability()