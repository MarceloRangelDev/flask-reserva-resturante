from flask_smorest import Blueprint, abort
from flask import request, jsonify
from marshmallow import ValidationError
from schemas import ReservaSchema
from models.reserva import Reserva
from auth import login_required

reserva_blp = Blueprint(
    'reserva',
    __name__,
    url_prefix='/api/reservas',
    description='Operações com reservas'
)

reserva_schema = ReservaSchema()
reservas_schema = ReservaSchema(many=True)

@reserva_blp.route('/', methods=['GET'])
@login_required
def listar_reservas():
    """Listar todas as reservas"""
    reservas = Reserva.listar_todos()
    return jsonify(reservas_schema.dump(reservas)), 200

@reserva_blp.route('/<reserva_id>', methods=['GET'])
@login_required
def obter_reserva(reserva_id):
    """Obter reserva por ID"""
    reserva = Reserva.obter_por_id(reserva_id)
    if not reserva:
        abort(404, message='Reserva não encontrado')
    return jsonify(reserva_schema.dump(reserva)), 200

@reserva_blp.route('/', methods=['POST'])
@login_required
def criar_reserva():
    """Criar nova reserva"""
    try:
        data = reserva_schema.load(request.get_json())
        reserva = Reserva.criar(data)
        return jsonify(reserva_schema.dump(reserva)), 201
    except ValidationError as err:
        abort(400, message=err.messages)

@reserva_blp.route('/<reserva_id>', methods=['PUT'])
@login_required
def atualizar_reserva(reserva_id):
    """Atualizar reserva"""
    try:
        data = reserva_schema.load(request.get_json(), partial=True)
        reserva = Reserva.atualizar(reserva_id, data)
        if not reserva:
            abort(404, message='Reserva não encontrada')
        return jsonify(reserva_schema.dump(reserva)), 200
    except ValidationError as err:
        abort(400, message=err.messages)

@reserva_blp.route('/<reserva_id>', methods=['DELETE'])
@login_required
def deletar_reserva(reserva_id):
    """Deletar reserva"""
    sucesso = Reserva.deletar(reserva_id)
    if not sucesso:
        abort(404, message='Reserva não encontrada')
    return jsonify({'message': 'Reserva deletada com sucesso'}), 200