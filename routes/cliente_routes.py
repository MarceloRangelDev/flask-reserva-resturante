from flask import Blueprint
from controllers.cliente_controller import ClienteController

cliente_bp = Blueprint('clientes', __name__, url_prefix='/clientes')

@cliente_bp.route('/')
def index():
    return ClienteController.index()

@cliente_bp.route('/novo', methods=['GET', 'POST'])
def create():
    return ClienteController.create()

@cliente_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
def edit(id):
    return ClienteController.edit(id)

@cliente_bp.route('/<int:id>/deletar', methods=['POST'])
def delete(id):
    return ClienteController.delete(id)