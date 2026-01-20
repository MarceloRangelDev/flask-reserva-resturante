from functools import wraps
from flask import request, redirect, url_for, session, flash
from models.usuario import Usuario

def criar_tokens(user_id):
    """Função fictícia para criar tokens de autenticação"""
    # Implementação real de criação de tokens JWT ou similares deve ser feita aqui
    access_token = f"access-token-for-user-{user_id}"
    refresh_token = f"refresh-token-for-user-{user_id}"
    return access_token, refresh_token
    
def token_required(f):
    """Decorator para proteger rotas que requerem autenticação"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa fazer login para acessar esta página', 'warning')
            return redirect(url_for('auth.login'))
        
        # Verifica se o usuário ainda existe no banco
        current_user = Usuario.get_by_id(session['user_id'])
        if not current_user:
            session.clear()
            flash('Usuário não encontrado. Faça login novamente', 'error')
            return redirect(url_for('auth.login'))
        
        request.current_user = current_user
        return f(*args, **kwargs)
    
    return decorated

def admin_required(f):
    """Decorator para proteger rotas que requerem privilégios de administrador"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa fazer login para acessar esta página', 'warning')
            return redirect(url_for('auth.login'))
        
        current_user = Usuario.get_by_id(session['user_id'])
        if not current_user or not current_user.get('is_admin'):
            flash('Acesso negado. Você não tem privilégios de administrador', 'error')
            return redirect(url_for('home'))
        
        request.current_user = current_user
        return f(*args, **kwargs)
    
    return decorated

def login_required(f):
    """Decorator para proteger rotas que requerem autenticação"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa fazer login para acessar esta página', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Retorna o usuário atual da sessão, se autenticado"""
    if 'user_id' not in session:
        return None
    
    return Usuario.get_by_id(session['user_id'])