from functools import wraps
from flask import request, redirect, url_for, session, flash
from models.usuario import Usuario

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

def get_current_user():
    """Retorna o usuário atual da sessão, se autenticado"""
    if 'user_id' not in session:
        return None
    
    return Usuario.get_by_id(session['user_id'])