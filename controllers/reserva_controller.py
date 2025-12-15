from flask import render_template, request, redirect, url_for, flash
from models.reserva import Reserva
from models.cliente import Cliente
from models.restaurante import Restaurante
import math

class ReservaController:
    @staticmethod
    def index():
        page = request.args.get('page', 1, type=int)
        order_by = request.args.get('order_by', 'data_reserva', type=str)
        order_dir = request.args.get('order_dir', 'desc', type=str)
        
        filters = {
            'cliente_nome': request.args.get('cliente_nome', '', type=str),
            'data_reserva': request.args.get('data_reserva', '', type=str),
            'status': request.args.get('status', '', type=str),
            'restaurante_id': request.args.get('restaurante_id', '', type=str),
            'pessoas_min': request.args.get('pessoas_min', '', type=str),
            'pessoas_max': request.args.get('pessoas_max', '', type=str)
        }
        per_page = 10
        
        reservas, total = Reserva.get_all(page, per_page, order_by, order_dir, filters)
        restaurantes, _ = Restaurante.get_all(per_page=1000)
        total_pages = math.ceil(total / per_page)
        
        return render_template('reservas/index.html', reservas=reservas, page=page, 
                             total_pages=total_pages, order_by=order_by,
                             order_dir=order_dir, restaurantes=restaurantes, filters=filters)

    @staticmethod
    def create():
        if request.method == 'POST':
            cliente_id = request.form.get('cliente_id', '').strip()
            novo_cliente = request.form.get('novo_cliente', '').strip()
            restaurante_id = request.form.get('restaurante_id', '').strip()
            data_reserva = request.form.get('data_reserva', '').strip()
            hora_reserva = request.form.get('hora_reserva', '').strip()
            numero_pessoas = request.form.get('numero_pessoas', '').strip()
            mesa_id = request.form.get('mesa_id', '').strip() or None
            observacoes = request.form.get('observacoes', '').strip() or None
            
            # Campos para novo cliente
            nome_cliente = request.form.get('nome_cliente', '').strip()
            telefone_cliente = request.form.get('telefone_cliente', '').strip()
            email_cliente = request.form.get('email_cliente', '').strip() or None
            
            # Validação básica
            if not restaurante_id or not data_reserva or not hora_reserva or not numero_pessoas:
                flash('Campos obrigatórios: restaurante, data, hora e número de pessoas', 'error')
                clientes, _ = Cliente.get_all(per_page=1000)
                restaurantes, _ = Restaurante.get_all(per_page=1000)
                return render_template('reservas/form.html', clientes=clientes, restaurantes=restaurantes)
            
            # Verificar se é cliente existente ou novo
            if novo_cliente == 'sim':
                if not nome_cliente or not telefone_cliente:
                    flash('Nome e telefone são obrigatórios para novo cliente', 'error')
                    clientes, _ = Cliente.get_all(per_page=1000)
                    restaurantes, _ = Restaurante.get_all(per_page=1000)
                    return render_template('reservas/form.html', clientes=clientes, restaurantes=restaurantes)
                
                # Verificar se já existe cliente com este telefone
                cliente_existente = Cliente.get_by_telefone(telefone_cliente)
                if cliente_existente:
                    flash('Já existe um cliente com este telefone', 'error')
                    clientes, _ = Cliente.get_all(per_page=1000)
                    restaurantes, _ = Restaurante.get_all(per_page=1000)
                    return render_template('reservas/form.html', clientes=clientes, restaurantes=restaurantes)
                
                # Criar novo cliente
                cliente_id = Cliente.create(nome_cliente, telefone_cliente, email_cliente)
            else:
                if not cliente_id:
                    flash('Selecione um cliente existente', 'error')
                    clientes, _ = Cliente.get_all(per_page=1000)
                    restaurantes, _ = Restaurante.get_all(per_page=1000)
                    return render_template('reservas/form.html', clientes=clientes, restaurantes=restaurantes)
            
            try:
                cliente_id = int(cliente_id)
                restaurante_id = int(restaurante_id)
                numero_pessoas = int(numero_pessoas)
                if mesa_id:
                    mesa_id = int(mesa_id)
            except ValueError:
                flash('Valores inválidos', 'error')
                clientes, _ = Cliente.get_all(per_page=1000)
                restaurantes, _ = Restaurante.get_all(per_page=1000)
                return render_template('reservas/form.html', clientes=clientes, restaurantes=restaurantes)
            
            Reserva.create(cliente_id, restaurante_id, data_reserva, hora_reserva, numero_pessoas, mesa_id, observacoes)
            flash('Reserva criada com sucesso', 'success')
            return redirect(url_for('reservas.index'))
        
        clientes, _ = Cliente.get_all(per_page=1000)
        restaurantes, _ = Restaurante.get_all(per_page=1000)
        return render_template('reservas/form.html', clientes=clientes, restaurantes=restaurantes)

    @staticmethod
    def edit(id):
        reserva = Reserva.get_by_id(id)
        if not reserva:
            flash('Reserva não encontrada', 'error')
            return redirect(url_for('reservas.index'))
        
        if request.method == 'POST':
            cliente_id = request.form.get('cliente_id', '').strip()
            restaurante_id = request.form.get('restaurante_id', '').strip()
            data_reserva = request.form.get('data_reserva', '').strip()
            hora_reserva = request.form.get('hora_reserva', '').strip()
            numero_pessoas = request.form.get('numero_pessoas', '').strip()
            mesa_id = request.form.get('mesa_id', '').strip() or None
            observacoes = request.form.get('observacoes', '').strip() or None
            status = request.form.get('status', 'confirmada').strip()
            
            if not cliente_id or not restaurante_id or not data_reserva or not hora_reserva or not numero_pessoas:
                flash('Campos obrigatórios: cliente, restaurante, data, hora e número de pessoas', 'error')
                clientes, _ = Cliente.get_all(per_page=1000)
                restaurantes, _ = Restaurante.get_all(per_page=1000)
                return render_template('reservas/form.html', reserva=reserva, clientes=clientes, restaurantes=restaurantes)
            
            try:
                cliente_id = int(cliente_id)
                restaurante_id = int(restaurante_id)
                numero_pessoas = int(numero_pessoas)
                if mesa_id:
                    mesa_id = int(mesa_id)
            except ValueError:
                flash('Valores inválidos', 'error')
                clientes, _ = Cliente.get_all(per_page=1000)
                restaurantes, _ = Restaurante.get_all(per_page=1000)
                return render_template('reservas/form.html', reserva=reserva, clientes=clientes, restaurantes=restaurantes)
            
            Reserva.update(id, cliente_id, restaurante_id, data_reserva, hora_reserva, numero_pessoas, mesa_id, observacoes, status)
            flash('Reserva atualizada com sucesso', 'success')
            return redirect(url_for('reservas.index'))
        
        clientes, _ = Cliente.get_all(per_page=1000)
        restaurantes, _ = Restaurante.get_all(per_page=1000)
        return render_template('reservas/form.html', reserva=reserva, clientes=clientes, restaurantes=restaurantes)

    @staticmethod
    def delete(id):
        Reserva.delete(id)
        flash('Reserva deletada com sucesso', 'success')
        return redirect(url_for('reservas.index'))
