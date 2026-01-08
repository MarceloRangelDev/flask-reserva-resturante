from flask import render_template, request, redirect, url_for, flash, jsonify
from models.reserva import Reserva
from models.cliente import Cliente
from models.restaurante import Restaurante
from models.mesa import Mesa
from datetime import datetime, date

class ReservaController:
    """Controller para gerenciar reservas"""
    
    @staticmethod
    def index():
        """Lista todas as reservas com paginação e filtros"""
        page = request.args.get('page', 1, type=int)
        per_page = 10
        
        # Filtros
        filters = {
            'cliente_nome': request.args.get('cliente_nome', ''),
            'data_reserva': request.args.get('data_reserva', ''),
            'status': request.args.get('status', ''),
            'restaurante_id': request.args.get('restaurante_id', '', type=str)
        }
        
        # Remove filtros vazios
        filters = {k: v for k, v in filters.items() if v}
        
        try:
            reservas, total = Reserva.get_all(page=page, per_page=per_page, filters=filters)
            restaurantes, _ = Restaurante.get_all(per_page=100)  # Para o filtro
            
            # Calcula informações de paginação
            total_pages = (total + per_page - 1) // per_page
            has_prev = page > 1
            has_next = page < total_pages
            
            return render_template('reservas/index.html', 
                                 reservas=reservas,
                                 restaurantes=restaurantes,
                                 page=page,
                                 total_pages=total_pages,
                                 has_prev=has_prev,
                                 has_next=has_next,
                                 filters=filters,
                                 total=total)
        except Exception as e:
            flash(f'Erro ao carregar reservas: {str(e)}', 'error')
            return render_template('reservas/index.html', reservas=[], total=0)

    @staticmethod
    def create():
        """Cria uma nova reserva"""
        if request.method == 'POST':
            cliente_id = request.form.get('cliente_id')
            restaurante_id = request.form.get('restaurante_id')
            data_reserva = request.form.get('data_reserva')
            hora_reserva = request.form.get('hora_reserva')
            numero_pessoas = request.form.get('numero_pessoas', type=int)
            mesa_id = request.form.get('mesa_id') or None
            observacoes = request.form.get('observacoes', '').strip()
            
            # Validações
            if not all([cliente_id, restaurante_id, data_reserva, hora_reserva, numero_pessoas]):
                flash('Todos os campos obrigatórios devem ser preenchidos', 'error')
                return redirect(url_for('reservas.create'))
            
            if numero_pessoas < 1:
                flash('Número de pessoas deve ser maior que zero', 'error')
                return redirect(url_for('reservas.create'))
            
            # Verifica se a data não é no passado
            try:
                data_obj = datetime.strptime(data_reserva, '%Y-%m-%d').date()
                if data_obj < date.today():
                    flash('Não é possível fazer reservas para datas passadas', 'error')
                    return redirect(url_for('reservas.create'))
            except ValueError:
                flash('Data inválida', 'error')
                return redirect(url_for('reservas.create'))
            
            try:
                # Verifica disponibilidade
                if not Reserva.check_availability(restaurante_id, data_reserva, hora_reserva, numero_pessoas):
                    flash('Não há capacidade disponível para esta data/hora', 'error')
                    return redirect(url_for('reservas.create'))
                
                # Verifica se a mesa está disponível (se especificada)
                if mesa_id and not Mesa.is_mesa_disponivel(mesa_id, data_reserva, hora_reserva):
                    flash('Mesa não disponível para esta data/hora', 'error')
                    return redirect(url_for('reservas.create'))
                
                reserva_id = Reserva.create(cliente_id, restaurante_id, data_reserva, hora_reserva, 
                                          numero_pessoas, mesa_id, observacoes)
                flash('Reserva criada com sucesso!', 'success')
                return redirect(url_for('reservas.view', id=reserva_id))
            except Exception as e:
                flash(f'Erro ao criar reserva: {str(e)}', 'error')
        
        # Carrega dados para o formulário
        try:
            clientes, _ = Cliente.get_all(per_page=100)
            restaurantes, _ = Restaurante.get_all(per_page=100)
        except Exception as e:
            clientes, restaurantes = [], []
            flash(f'Erro ao carregar dados: {str(e)}', 'error')
        
        return render_template('reservas/form.html', clientes=clientes, restaurantes=restaurantes)

    @staticmethod
    def edit(id):
        """Edita uma reserva existente"""
        reserva = Reserva.get_by_id(id)
        if not reserva:
            flash('Reserva não encontrada', 'error')
            return redirect(url_for('reservas.index'))
        
        if request.method == 'POST':
            cliente_id = request.form.get('cliente_id')
            restaurante_id = request.form.get('restaurante_id')
            data_reserva = request.form.get('data_reserva')
            hora_reserva = request.form.get('hora_reserva')
            numero_pessoas = request.form.get('numero_pessoas', type=int)
            mesa_id = request.form.get('mesa_id') or None
            observacoes = request.form.get('observacoes', '').strip()
            status = request.form.get('status', 'confirmada')
            
            # Validações
            if not all([cliente_id, restaurante_id, data_reserva, hora_reserva, numero_pessoas]):
                flash('Todos os campos obrigatórios devem ser preenchidos', 'error')
                return render_template('reservas/form.html', reserva=reserva)
            
            try:
                Reserva.update(id, cliente_id, restaurante_id, data_reserva, hora_reserva,
                             numero_pessoas, mesa_id, observacoes, status)
                flash('Reserva atualizada com sucesso!', 'success')
                return redirect(url_for('reservas.view', id=id))
            except Exception as e:
                flash(f'Erro ao atualizar reserva: {str(e)}', 'error')
        
        # Carrega dados para o formulário
        try:
            clientes, _ = Cliente.get_all(per_page=100)
            restaurantes, _ = Restaurante.get_all(per_page=100)
        except Exception as e:
            clientes, restaurantes = [], []
            flash(f'Erro ao carregar dados: {str(e)}', 'error')
        
        return render_template('reservas/form.html', reserva=reserva, clientes=clientes, restaurantes=restaurantes)

    @staticmethod
    def cancel(id):
        """Cancela uma reserva"""
        try:
            reserva = Reserva.get_by_id(id)
            if not reserva:
                flash('Reserva não encontrada', 'error')
            else:
                Reserva.cancel(id)
                flash('Reserva cancelada com sucesso!', 'success')
        except Exception as e:
            flash(f'Erro ao cancelar reserva: {str(e)}', 'error')
        
        return redirect(url_for('reservas.index'))

    @staticmethod
    def finish(id):
        """Finaliza uma reserva"""
        try:
            reserva = Reserva.get_by_id(id)
            if not reserva:
                flash('Reserva não encontrada', 'error')
            else:
                Reserva.finish(id)
                flash('Reserva finalizada com sucesso!', 'success')
        except Exception as e:
            flash(f'Erro ao finalizar reserva: {str(e)}', 'error')
        
        return redirect(url_for('reservas.index'))

    @staticmethod
    def view(id):
        """Visualiza detalhes de uma reserva"""
        reserva = Reserva.get_by_id(id)
        if not reserva:
            flash('Reserva não encontrada', 'error')
            return redirect(url_for('reservas.index'))
        
        return render_template('reservas/view.html', reserva=reserva)

    @staticmethod
    def api_mesas(restaurante_id):
        """API para buscar mesas disponíveis de um restaurante"""
        data_reserva = request.args.get('data_reserva')
        hora_reserva = request.args.get('hora_reserva')
        numero_pessoas = request.args.get('numero_pessoas', type=int)
        
        if not all([data_reserva, hora_reserva, numero_pessoas]):
            return jsonify({'error': 'Parâmetros obrigatórios: data_reserva, hora_reserva, numero_pessoas'}), 400
        
        try:
            mesas = Mesa.get_mesas_disponiveis(restaurante_id, data_reserva, hora_reserva, numero_pessoas)
            return jsonify({'mesas': mesas})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @staticmethod
    def api_availability():
        """API para verificar disponibilidade"""
        restaurante_id = request.args.get('restaurante_id')
        data_reserva = request.args.get('data_reserva')
        hora_reserva = request.args.get('hora_reserva')
        numero_pessoas = request.args.get('numero_pessoas', type=int)
        
        if not all([restaurante_id, data_reserva, hora_reserva, numero_pessoas]):
            return jsonify({'available': False, 'message': 'Parâmetros obrigatórios não fornecidos'})
        
        try:
            available = Reserva.check_availability(restaurante_id, data_reserva, hora_reserva, numero_pessoas)
            capacidade_disponivel = Restaurante.get_available_capacity(restaurante_id, data_reserva, hora_reserva)
            
            return jsonify({
                'available': available,
                'capacidade_disponivel': capacidade_disponivel,
                'message': 'Disponível' if available else 'Sem capacidade disponível'
            })
        except Exception as e:
            return jsonify({'available': False, 'message': str(e)})