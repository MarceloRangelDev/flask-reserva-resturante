from flask import render_template, request, redirect, url_for, flash
from models.restaurante import Restaurante
import math

class LojaController:
    @staticmethod
    def index():
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search', '', type=str)
        per_page = 10
        
        lojas, total = Restaurante.get_all(page, per_page, search)
        total_pages = math.ceil(total / per_page)
        
        return render_template('lojas/index.html', lojas=lojas, page=page, 
                             total_pages=total_pages, search=search)

    @staticmethod
    def create():
        if request.method == 'POST':
            nome = request.form.get('nome', '').strip()
            endereco = request.form.get('endereco', '').strip()
            telefone = request.form.get('telefone', '').strip()
            email = request.form.get('email', '').strip()
            capacidade_total = request.form.get('capacidade_total', 50, type=int)
            
            if not nome or not endereco or not telefone:
                flash('Todos os campos são obrigatórios', 'error')
                return render_template('lojas/form.html')
            
            Restaurante.create(nome, endereco, telefone, email, capacidade_total)
            flash('Restaurante criado com sucesso', 'success')
            return redirect(url_for('lojas.index'))
        
        return render_template('lojas/form.html')

    @staticmethod
    def edit(id):
        loja = Restaurante.get_by_id(id)
        if not loja:
            flash('Restaurante não encontrado', 'error')
            return redirect(url_for('lojas.index'))
        
        if request.method == 'POST':
            nome = request.form.get('nome', '').strip()
            endereco = request.form.get('endereco', '').strip()
            telefone = request.form.get('telefone', '').strip()
            email = request.form.get('email', '').strip()
            capacidade_total = request.form.get('capacidade_total', 50, type=int)
            
            if not nome or not endereco or not telefone:
                flash('Todos os campos são obrigatórios', 'error')
                return render_template('lojas/form.html', loja=loja)
            
            Restaurante.update(id, nome, endereco, telefone, email, capacidade_total)
            flash('Restaurante atualizado com sucesso', 'success')
            return redirect(url_for('lojas.index'))
        
        return render_template('lojas/form.html', loja=loja)

    @staticmethod
    def delete(id):
        Restaurante.delete(id)
        flash('Restaurante deletado com sucesso', 'success')
        return redirect(url_for('lojas.index'))
