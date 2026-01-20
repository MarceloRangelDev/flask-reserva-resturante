from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.usuario import Usuario

auth_bps = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bps.route('/login', methods=['GET', 'POST'])
def login():
    """Página e processamento de login"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validações básicas
        if not email or not password:
            flash('Email e senha são obrigatórios', 'error')
            return render_template('auth/login.html')
        
        try:
            # Autentica o usuário
            usuario = Usuario.authenticate(email, password)
            if usuario:
                # Salva dados na sessão
                session['user_id'] = usuario['id']
                session['user_name'] = usuario['nome']
                session['user_email'] = usuario['email']
                session['is_admin'] = usuario['is_admin']
                
                flash(f'Bem-vindo, {usuario["nome"]}!', 'success')
                
                # Redireciona para página solicitada ou home
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('home'))
            else:
                flash('Email ou senha incorretos', 'error')
        except Exception as e:
            flash(f'Erro no login: {str(e)}', 'error')
    
    return render_template('auth/login.html')

@auth_bps.route('/register', methods=['GET', 'POST'])
def register():
    """Página e processamento de cadastro"""
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        cpf = request.form.get('cpf', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validações básicas
        if not all([nome, email, cpf, password, confirm_password]):
            flash('Todos os campos são obrigatórios', 'error')
            return render_template('auth/register.html')
        
        if password != confirm_password:
            flash('As senhas não coincidem', 'error')
            return render_template('auth/register.html')
        
        try:
            # Cria o usuário
            user_id = Usuario.create(nome, email, cpf, password)
            flash('Cadastro realizado com sucesso! Faça login para continuar', 'success')
            return redirect(url_for('auth.login'))
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash(f'Erro no cadastro: {str(e)}', 'error')
    
    return render_template('auth/register.html')

@auth_bps.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Página e processamento de recuperação de senha"""
    if request.method == 'POST':
        cpf = request.form.get('cpf', '').strip()
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validações básicas
        if not all([cpf, new_password, confirm_password]):
            flash('Todos os campos são obrigatórios', 'error')
            return render_template('auth/forgot_password.html')
        
        if new_password != confirm_password:
            flash('As senhas não coincidem', 'error')
            return render_template('auth/forgot_password.html')
        
        try:
            # Redefine a senha
            Usuario.reset_password_by_cpf(cpf, new_password)
            flash('Senha redefinida com sucesso! Faça login com a nova senha', 'success')
            return redirect(url_for('auth.login'))
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash(f'Erro na recuperação: {str(e)}', 'error')
    
    return render_template('auth/forgot_password.html')

@auth_bps.route('/logout')
def logout():
    """Logout do usuário"""
    session.clear()
    flash('Logout realizado com sucesso', 'info')
    return redirect(url_for('auth.login'))

@auth_bps.route('/profile', methods=['GET', 'POST'])
def profile():
    """Página de perfil do usuário"""
    from auth import get_current_user
    
    # Verifica se está autenticado
    current_user = get_current_user()
    if not current_user:
        flash('Você precisa fazer login para acessar esta página', 'warning')
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        
        if not nome or not email:
            flash('Nome e email são obrigatórios', 'error')
            return render_template('auth/profile.html', user=current_user)
        
        try:
            # Atualizar perfil
            Usuario.update_profile(current_user['id'], nome, email)
            
            # Upload de avatar se fornecido
            if 'avatar' in request.files:
                file = request.files['avatar']
                if file and file.filename != '' and file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                    avatar_data = file.read()
                    if len(avatar_data) <= 5 * 1024 * 1024:  # 5MB max
                        Usuario.update_avatar(current_user['id'], avatar_data)
                        flash('Perfil e avatar atualizados com sucesso!', 'success')
                    else:
                        flash('Arquivo muito grande. Máximo 5MB.', 'error')
                        return render_template('auth/profile.html', user=current_user)
                else:
                    flash('Perfil atualizado com sucesso!', 'success')
            else:
                flash('Perfil atualizado com sucesso!', 'success')
            
            # Atualiza dados na sessão
            session['user_name'] = nome
            session['user_email'] = email
            return redirect(url_for('auth.profile'))
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash(f'Erro ao atualizar perfil: {str(e)}', 'error')
    
    return render_template('auth/profile.html', user=current_user)

@auth_bps.route('/change-password', methods=['GET', 'POST'])
def change_password():
    """Página para alterar senha"""
    from auth import get_current_user
    
    current_user = get_current_user()
    if not current_user:
        flash('Você precisa fazer login para acessar esta página', 'warning')
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not all([current_password, new_password, confirm_password]):
            flash('Todos os campos são obrigatórios', 'error')
            return render_template('auth/change_password.html')
        
        if new_password != confirm_password:
            flash('As novas senhas não coincidem', 'error')
            return render_template('auth/change_password.html')
        
        try:
            Usuario.change_password(current_user['id'], current_password, new_password)
            flash('Senha alterada com sucesso!', 'success')
            return redirect(url_for('auth.profile'))
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash(f'Erro ao alterar senha: {str(e)}', 'error')
    
    return render_template('auth/change_password.html')