from flask import request, render_template, redirect, url_for, flash
from models.cliente import Cliente

class ClienteController:
    @staticmethod
    def index():
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search', '', type=str)
        clientes, total = Cliente.get_all(page=page, search=search)
        return render_template('clientes/index.html', clientes=clientes, total=total, page=page, search=search)
    
    @staticmethod
    def create():
        if request.method == 'POST':
            nome = request.form['nome']
            telefone = request.form['telefone']
            email = request.form.get('email')
            
            try:
                Cliente.create(nome, telefone, email)
                flash('Cliente criado com sucesso!', 'success')
                return redirect(url_for('clientes.index'))
            except Exception as e:
                flash(f'Erro ao criar cliente: {str(e)}', 'error')
        
        return render_template('clientes/form.html')
    
    @staticmethod
    def edit(id):
        cliente = Cliente.get_by_id(id)
        if not cliente:
            flash('Cliente não encontrado!', 'error')
            return redirect(url_for('clientes.index'))
        
        if request.method == 'POST':
            nome = request.form['nome']
            telefone = request.form['telefone']
            email = request.form.get('email')
            
            try:
                Cliente.update(id, nome, telefone, email)
                flash('Cliente atualizado com sucesso!', 'success')
                return redirect(url_for('clientes.index'))
            except Exception as e:
                flash(f'Erro ao atualizar cliente: {str(e)}', 'error')
        
        return render_template('clientes/form.html', cliente=cliente)
    
    @staticmethod
    def delete(id):
        try:
            Cliente.delete(id)
            flash('Cliente removido com sucesso!', 'success')
        except Exception as e:
            flash(f'Erro ao remover cliente: {str(e)}', 'error')
        return redirect(url_for('clientes.index'))