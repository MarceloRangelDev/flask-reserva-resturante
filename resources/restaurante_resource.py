from flask_smorest import Blueprint, abort
from flask import request, jsonify
from marshmallow import ValidationError
from schemas import RestauranteSchema
from models.restaurante import Restaurante
from auth import login_required

restaurante_blp = Blueprint(
    'restaurante',
    __name__,
    url_prefix='/api/restaurantes',
    description='Operações com restaurantes'
)

restaurante_schema = RestauranteSchema()
restaurantes_schema = RestauranteSchema(many=True)

@restaurante_blp.route('/', methods=['GET'])
def listar_restaurantes():
    """Listar todos os restaurantes"""
    restaurantes = Restaurante.listar_todos()
    return jsonify(restaurantes_schema.dump(restaurantes)), 200

@restaurante_blp.route('/<restaurante_id>', methods=['GET'])
def obter_restaurante(restaurante_id):
    """Obter restaurante por ID"""
    restaurante = Restaurante.obter_por_id(restaurante_id)
    if not restaurante:
        abort(404, message='Restaurante não encontrado')
    return jsonify(restaurante_schema.dump(restaurante)), 200

@restaurante_blp.route('/', methods=['POST'])
@login_required
def criar_restaurante():
    """Criar novo restaurante"""
    try:
        data = restaurante_schema.load(request.get_json())
        restaurante = Restaurante.criar(data)
        return jsonify(restaurante_schema.dump(restaurante)), 201
    except ValidationError as err:
        abort(400, message=err.messages)

@restaurante_blp.route('/<restaurante_id>', methods=['PUT'])
@login_required
def atualizar_restaurante(restaurante_id):
    """Atualizar restaurante"""
    try:
        data = restaurante_schema.load(request.get_json(), partial=True)
        restaurante = Restaurante.atualizar(restaurante_id, data)
        if not restaurante:
            abort(404, message='Restaurante não encontrado')
        return jsonify(restaurante_schema.dump(restaurante)), 200
    except ValidationError as err:
        abort(400, message=err.messages)

@restaurante_blp.route('/<restaurante_id>', methods=['DELETE'])
@login_required
def deletar_restaurante(restaurante_id):
    """Deletar restaurante"""
    sucesso = Restaurante.deletar(restaurante_id)
    if not sucesso:
        abort(404, message='Restaurante não encontrado')
    return jsonify({'message': 'Restaurante deletado com sucesso'}), 200