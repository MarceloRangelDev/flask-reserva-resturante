from flask import Blueprint
from controllers.loja_controller import LojaController

lojas_bp = Blueprint('lojas', __name__, url_prefix='/lojas')

lojas_bp.route('/', methods=['GET'])(LojaController.index)
lojas_bp.route('/create', methods=['GET', 'POST'])(LojaController.create)
lojas_bp.route('/edit/<int:id>', methods=['GET', 'POST'])(LojaController.edit)
lojas_bp.route('/delete/<int:id>', methods=['POST'])(LojaController.delete)
