from flask_smorest import Blueprint, abort
from flask import request, jsonify
from marshmallow import ValidationError
from schemas import UsuarioSchema
from models.usuario import Usuario
from auth import criar_tokens

auth_blp = Blueprint(
    'auth',
    __name__,
    url_prefix='/api/auth',
    description='Operações de autenticação'
)

usuario_schema = UsuarioSchema()
usuarios_schema = UsuarioSchema(many=True)

@auth_blp.route('/register', methods=['POST'])
def register():
    """Registrar novo usuário"""
    try:
        data = usuario_schema.load(request.get_json())
        usuario = Usuario.criar_usuario(data)
        return jsonify(usuario_schema.dump(usuario)), 201
    except ValidationError as err:
        abort(400, message=err.messages)
    except Exception as e:
        abort(400, message=str(e))

@auth_blp.route('/login', methods=['POST'])
def login():
    """Fazer login"""
    data = request.get_json()
    usuario = Usuario.autenticar(data.get('email'), data.get('senha'))
    if not usuario:
        abort(401, message='Credenciais inválidas')
    
    access_token, refresh_token = criar_tokens(usuario['id'])
    return jsonify({
        'usuario': usuario_schema.dump(usuario),
        'access_token': access_token,
        'refresh_token': refresh_token
    }), 200