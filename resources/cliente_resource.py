from flask_smorest import Blueprint, abort
from flask import request, jsonify
from marshmallow import ValidationError
from schemas import ClienteSchema
from models.cliente import Cliente
# from auth import get_current_user, login_required
from auth import login_required

cliente_blp = Blueprint(
    'cliente',
    __name__,
    url_prefix='/api/clientes',
    description='Operações com clientes'
)

cliente_schema = ClienteSchema()
clientes_schema = ClienteSchema(many=True)

@cliente_blp.route('/', methods=['GET'])
@login_required
def listar_clientes():
    """Listar todos os clientes"""
    clientes = Cliente.listar_todos()
    return jsonify(clientes_schema.dump(clientes)), 200

@cliente_blp.route('/<cliente_id>', methods=['GET'])
@login_required
def obter_cliente(cliente_id):
    """Obter cliente por ID"""
    cliente = Cliente.obter_por_id(cliente_id)
    if not cliente:
        abort(404, message='Cliente não encontrado')
    return jsonify(cliente_schema.dump(cliente)), 200

@cliente_blp.route('/', methods=['POST'])
@login_required
def criar_cliente():
    """Criar novo cliente"""
    try:
        data = cliente_schema.load(request.get_json())
        cliente = Cliente.criar(data)
        return jsonify(cliente_schema.dump(cliente)), 201
    except ValidationError as err:
        abort(400, message=err.messages)

@cliente_blp.route('/<cliente_id>', methods=['PUT'])
@login_required
def atualizar_cliente(cliente_id):
    """Atualizar cliente"""
    try:
        data = cliente_schema.load(request.get_json(), partial=True)
        cliente = Cliente.atualizar(cliente_id, data)
        if not cliente:
            abort(404, message='Cliente não encontrado')
        return jsonify(cliente_schema.dump(cliente)), 200
    except ValidationError as err:
        abort(400, message=err.messages)

@cliente_blp.route('/<cliente_id>', methods=['DELETE'])
@login_required
def deletar_cliente(cliente_id):
    """Deletar cliente"""
    sucesso = Cliente.deletar(cliente_id)
    if not sucesso:
        abort(404, message='Cliente não encontrado')
    return jsonify({'message': 'Cliente deletado com sucesso'}), 200