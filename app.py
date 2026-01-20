from flask import Flask, redirect, url_for, render_template, send_file, request, flash, jsonify
from flask_smorest import Api
from models.database import init_db
from models.usuario import Usuario
from models.restaurante import Restaurante
# from routes.auth_routes import auth_bps
# from routes.restaurante_routes import restaurantes_bps
# from routes.cliente_routes import clientes_bps
# from routes.reserva_routes import reservas_bps
from resources.auth_resource import auth_blp
from resources.cliente_resource import cliente_blp
from resources.restaurante_resource import restaurante_blp
from resources.reserva_resource import reserva_blp
from auth import get_current_user
from utils.avatar_helper import avatar_url, avatar_img_tag
import os
import io
import base64

# Configuração da aplicação Flask
app = Flask(__name__)

# Configurações de segurança
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'sua_chave_secreta_super_segura_aqui_2024')

app.config["PROPAGATE_EXCEPTIONS"] = True
app.config["API_TITLE"] = "Minha API"
app.config["API_VERSION"] = "v1"
app.config["OPENAPI_VERSION"] = "3.0.3"
app.config["OPENAPI_URL_PREFIX"] = "/docs"
app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"
app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"



# Registra blueprints
# app.register_blueprint(auth_bps)
# app.register_blueprint(restaurantes_bps)
# app.register_blueprint(clientes_bps)
# app.register_blueprint(reservas_bps)

# Inicializar API
api = Api(app)

# Registrar blueprints
api.register_blueprint(auth_blp)
api.register_blueprint(cliente_blp)
api.register_blueprint(restaurante_blp)
api.register_blueprint(reserva_blp)


# Context processor para disponibilizar usuário atual em todos os templates
@app.context_processor
def inject_user():
    return dict(current_user=get_current_user(), avatar_url=avatar_url, avatar_img_tag=avatar_img_tag)

# Rota principal
@app.route("/")
def home():
    """Página inicial do sistema"""
    current_user = get_current_user()
    
    # Se não estiver logado, redireciona para login
    if not current_user:
        return redirect(url_for('auth.login'))
    
    # Se estiver logado, mostra dashboard
    return render_template('dashboard.html', user=current_user)

@app.route('/avatar/user/<user_id>')
def user_avatar(user_id):
    """Serve avatar do usuário"""
    avatar_base64 = Usuario.get_avatar_base64(user_id)
    if avatar_base64:
        avatar_data = base64.b64decode(avatar_base64)
        return send_file(io.BytesIO(avatar_data), mimetype='image/png')
    return '', 404

@app.route('/avatar/restaurant/<restaurant_id>')
def restaurant_avatar(restaurant_id):
    """Serve avatar do restaurante"""
    avatar_base64 = Restaurante.get_avatar_base64(restaurant_id)
    if avatar_base64:
        avatar_data = base64.b64decode(avatar_base64)
        return send_file(io.BytesIO(avatar_data), mimetype='image/png')
    return '', 404

@app.route('/upload-avatar', methods=['POST'])
def upload_avatar():
    """Upload de avatar do usuário"""
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('auth.login'))
    
    if 'avatar' not in request.files:
        flash('Nenhum arquivo selecionado', 'error')
        return redirect(url_for('auth.profile'))
    
    file = request.files['avatar']
    if file.filename == '':
        flash('Nenhum arquivo selecionado', 'error')
        return redirect(url_for('auth.profile'))
    
    if file and file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
        try:
            # Ler arquivo como bytes
            avatar_data = file.read()
            
            # Atualizar avatar no banco
            Usuario.update_avatar(current_user['id'], avatar_data)
            flash('Avatar atualizado com sucesso!', 'success')
        except Exception as e:
            flash(f'Erro ao atualizar avatar: {str(e)}', 'error')
    else:
        flash('Formato de arquivo inválido. Use PNG, JPG, JPEG ou GIF.', 'error')
    
    return redirect(url_for('auth.profile'))


if __name__ == "__main__":
    # Inicializa o banco de dados
    print("Inicializando banco de dados...")
    init_db()
    
    # Inicia a aplicação
    print("Iniciando servidor Flask...")
    print("Acesse: http://localhost:5001")
    print("Usuário admin: admin@restaurant.com / admin123")
    app.run(debug=True, port=5001, host='0.0.0.0')