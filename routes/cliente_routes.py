from flask import Blueprint, render_template, request, redirect, url_for, flash
from auth import token_required
from models.cliente import Cliente

clientes_bps = Blueprint('clientes', __name__, url_prefix='/clientes')

@clientes_bps.route('/')
@token_required
def index():
    """Lista todos os clientes com paginação e busca"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    per_page = 10
    
    try:
        clientes, total = Cliente.get_all(page=page, per_page=per_page, search=search)
        
        # Calcula informações de paginação
        total_pages = (total + per_page - 1) // per_page
        has_prev = page > 1
        has_next = page < total_pages
        
        return render_template('clientes/index.html', 
                             clientes=clientes,
                             page=page,
                             total_pages=total_pages,
                             has_prev=has_prev,
                             has_next=has_next,
                             search=search,
                             total=total)
    except Exception as e:
        flash(f'Erro ao carregar clientes: {str(e)}', 'error')
        return render_template('clientes/index.html', clientes=[], total=0)

@clientes_bps.route('/create', methods=['GET', 'POST'])
@token_required
def create():
    """Cria um novo cliente"""
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        telefone = request.form.get('telefone', '').strip()
        email = request.form.get('email', '').strip()
        
        # Validações
        if not all([nome, telefone]):
            flash('Nome e telefone são obrigatórios', 'error')
            return render_template('clientes/form.html')
        
        try:
            Cliente.create(nome, telefone, email)
            flash('Cliente criado com sucesso!', 'success')
            return redirect(url_for('clientes.index'))
        except Exception as e:
            flash(f'Erro ao criar cliente: {str(e)}', 'error')
    
    return render_template('clientes/form.html')

@clientes_bps.route('/edit/<string:id>', methods=['GET', 'POST'])
@token_required
def edit(id):
    """Edita um cliente existente"""
    cliente = Cliente.get_by_id(id)
    if not cliente:
        flash('Cliente não encontrado', 'error')
        return redirect(url_for('clientes.index'))
    
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        telefone = request.form.get('telefone', '').strip()
        email = request.form.get('email', '').strip()
        
        # Validações
        if not all([nome, telefone]):
            flash('Nome e telefone são obrigatórios', 'error')
            return render_template('clientes/form.html', cliente=cliente)
        
        try:
            Cliente.update(id, nome, telefone, email)
            flash('Cliente atualizado com sucesso!', 'success')
            return redirect(url_for('clientes.index'))
        except Exception as e:
            flash(f'Erro ao atualizar cliente: {str(e)}', 'error')
    
    return render_template('clientes/form.html', cliente=cliente)

@clientes_bps.route('/delete/<string:id>', methods=['POST'])
@token_required
def delete(id):
    """Remove um cliente"""
    try:
        cliente = Cliente.get_by_id(id)
        if not cliente:
            flash('Cliente não encontrado', 'error')
        else:
            Cliente.delete(id)
            flash('Cliente removido com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover cliente: {str(e)}', 'error')
    
    return redirect(url_for('clientes.index'))

@clientes_bps.route('/view/<string:id>')
@token_required
def view(id):
    """Visualiza detalhes de um cliente e suas reservas"""
    cliente = Cliente.get_by_id(id)
    if not cliente:
        flash('Cliente não encontrado', 'error')
        return redirect(url_for('clientes.index'))
    
    # Busca reservas do cliente
    try:
        reservas = Cliente.get_reservas_cliente(id)
    except Exception as e:
        reservas = []
        flash(f'Erro ao carregar reservas: {str(e)}', 'warning')
    
    return render_template('clientes/view.html', cliente=cliente, reservas=reservas)