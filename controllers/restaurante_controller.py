from flask import render_template, request, redirect, url_for, flash
from models.restaurante import Restaurante

class RestauranteController:
    """Controller para gerenciar restaurantes"""
    
    @staticmethod
    def index():
        """Lista todos os restaurantes com paginação e busca"""
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search', '', type=str)
        per_page = 10
        
        try:
            restaurantes, total = Restaurante.get_all(page=page, per_page=per_page, search=search)
            
            # Calcula informações de paginação
            total_pages = (total + per_page - 1) // per_page
            has_prev = page > 1
            has_next = page < total_pages
            
            return render_template('restaurantes/index.html', 
                                 restaurantes=restaurantes,
                                 page=page,
                                 total_pages=total_pages,
                                 has_prev=has_prev,
                                 has_next=has_next,
                                 search=search,
                                 total=total)
        except Exception as e:
            flash(f'Erro ao carregar restaurantes: {str(e)}', 'error')
            return render_template('restaurantes/index.html', restaurantes=[], total=0)

    @staticmethod
    def create():
        """Cria um novo restaurante"""
        if request.method == 'POST':
            nome = request.form.get('nome', '').strip()
            endereco = request.form.get('endereco', '').strip()
            telefone = request.form.get('telefone', '').strip()
            email = request.form.get('email', '').strip()
            capacidade_total = request.form.get('capacidade_total', 50, type=int)
            horario_abertura = request.form.get('horario_abertura', '11:00')
            horario_fechamento = request.form.get('horario_fechamento', '23:00')
            descricao = request.form.get('descricao', '').strip()
            
            # Validações
            if not all([nome, endereco, telefone]):
                flash('Nome, endereço e telefone são obrigatórios', 'error')
                return render_template('restaurantes/form.html')
            
            if capacidade_total < 1:
                flash('Capacidade deve ser maior que zero', 'error')
                return render_template('restaurantes/form.html')
            
            try:
                Restaurante.create(nome, endereco, telefone, email, capacidade_total,
                                 horario_abertura, horario_fechamento, descricao)
                flash('Restaurante criado com sucesso!', 'success')
                return redirect(url_for('restaurantes.index'))
            except Exception as e:
                flash(f'Erro ao criar restaurante: {str(e)}', 'error')
        
        return render_template('restaurantes/form.html')

    @staticmethod
    def edit(id):
        """Edita um restaurante existente"""
        restaurante = Restaurante.get_by_id(id)
        if not restaurante:
            flash('Restaurante não encontrado', 'error')
            return redirect(url_for('restaurantes.index'))
        
        if request.method == 'POST':
            nome = request.form.get('nome', '').strip()
            endereco = request.form.get('endereco', '').strip()
            telefone = request.form.get('telefone', '').strip()
            email = request.form.get('email', '').strip()
            capacidade_total = request.form.get('capacidade_total', 50, type=int)
            horario_abertura = request.form.get('horario_abertura', '11:00')
            horario_fechamento = request.form.get('horario_fechamento', '23:00')
            descricao = request.form.get('descricao', '').strip()
            
            # Validações
            if not all([nome, endereco, telefone]):
                flash('Nome, endereço e telefone são obrigatórios', 'error')
                return render_template('restaurantes/form.html', restaurante=restaurante)
            
            if capacidade_total < 1:
                flash('Capacidade deve ser maior que zero', 'error')
                return render_template('restaurantes/form.html', restaurante=restaurante)
            
            try:
                Restaurante.update(id, nome, endereco, telefone, email, capacidade_total,
                                 horario_abertura, horario_fechamento, descricao)
                flash('Restaurante atualizado com sucesso!', 'success')
                return redirect(url_for('restaurantes.index'))
            except Exception as e:
                flash(f'Erro ao atualizar restaurante: {str(e)}', 'error')
        
        return render_template('restaurantes/form.html', restaurante=restaurante)

    @staticmethod
    def delete(id):
        """Desativa um restaurante"""
        try:
            restaurante = Restaurante.get_by_id(id)
            if not restaurante:
                flash('Restaurante não encontrado', 'error')
            else:
                Restaurante.delete(id)
                flash('Restaurante desativado com sucesso!', 'success')
        except Exception as e:
            flash(f'Erro ao desativar restaurante: {str(e)}', 'error')
        
        return redirect(url_for('restaurantes.index'))

    @staticmethod
    def view(id):
        """Visualiza detalhes de um restaurante"""
        restaurante = Restaurante.get_by_id(id)
        if not restaurante:
            flash('Restaurante não encontrado', 'error')
            return redirect(url_for('restaurantes.index'))
        
        # Buscar estatísticas
        try:
            from models.reserva import Reserva
            stats = Reserva.get_stats_restaurante(id)
        except Exception as e:
            stats = {
                'reservas_hoje': 0,
                'reservas_mes': 0,
                'taxa_ocupacao': 0,
                'pessoas_hoje': 0,
                'capacidade_total': restaurante.get('capacidade_total', 0)
            }
        
        return render_template('restaurantes/view.html', restaurante=restaurante, stats=stats)