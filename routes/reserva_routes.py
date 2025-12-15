from flask import Blueprint
from controllers.reserva_controller import ReservaController

reservas_bp = Blueprint('reservas', __name__, url_prefix='/reservas')

reservas_bp.route('/', methods=['GET'])(ReservaController.index)
reservas_bp.route('/create', methods=['GET', 'POST'])(ReservaController.create)
reservas_bp.route('/edit/<int:id>', methods=['GET', 'POST'])(ReservaController.edit)
reservas_bp.route('/delete/<int:id>', methods=['POST'])(ReservaController.delete)
