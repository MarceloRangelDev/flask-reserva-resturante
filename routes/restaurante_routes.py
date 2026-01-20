from flask import Blueprint
from auth import token_required
from controllers.restaurante_controller import RestauranteController

restaurantes_bps = Blueprint('restaurantes', __name__, url_prefix='/restaurantes')

@restaurantes_bps.route('/', methods=['GET'])
@token_required
def index():
    return RestauranteController.index()

@restaurantes_bps.route('/create', methods=['GET', 'POST'])
@token_required
def create():
    return RestauranteController.create()

@restaurantes_bps.route('/edit/<string:id>', methods=['GET', 'POST'])
@token_required
def edit(id):
    return RestauranteController.edit(id)

@restaurantes_bps.route('/delete/<string:id>', methods=['POST'])
@token_required
def delete(id):
    return RestauranteController.delete(id)

@restaurantes_bps.route('/view/<string:id>', methods=['GET'])
@token_required
def view(id):
    return RestauranteController.view(id)