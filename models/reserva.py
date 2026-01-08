from models.database import get_db
from datetime import datetime, date, time
import uuid

class Reserva:
    """Modelo para gerenciar reservas do sistema"""
    
    @staticmethod
    def get_all(page=1, per_page=10, order_by='data_reserva', order_dir='desc', filters=None):
        """Busca todas as reservas com paginação, ordenação e filtros"""
        offset = (page - 1) * per_page
        allowed_columns = ['id', 'data_reserva', 'hora_reserva', 'numero_pessoas', 'status', 'cliente_nome', 'restaurante_nome']
        order_column = order_by if order_by in allowed_columns else 'data_reserva'
        direction = 'DESC' if order_dir == 'desc' else 'ASC'
        
        if filters is None:
            filters = {}
        
        with get_db() as conn:
            where_clauses = []
            params = []
            
            # Filtro por nome do cliente
            if filters.get('cliente_nome'):
                where_clauses.append('c.nome LIKE ?')
                params.append(f"%{filters['cliente_nome']}%")
            
            # Filtro por data de reserva
            if filters.get('data_reserva'):
                where_clauses.append('r.data_reserva = ?')
                params.append(filters['data_reserva'])
            
            # Filtro por status
            if filters.get('status'):
                where_clauses.append('r.status = ?')
                params.append(filters['status'])
            
            # Filtro por restaurante
            if filters.get('restaurante_id'):
                where_clauses.append('r.restaurante_id = ?')
                params.append(filters['restaurante_id'])
            
            # Filtro por número mínimo de pessoas
            if filters.get('pessoas_min'):
                where_clauses.append('r.numero_pessoas >= ?')
                params.append(int(filters['pessoas_min']))
            
            # Filtro por número máximo de pessoas
            if filters.get('pessoas_max'):
                where_clauses.append('r.numero_pessoas <= ?')
                params.append(int(filters['pessoas_max']))
            
            where_clause = 'WHERE ' + ' AND '.join(where_clauses) if where_clauses else ''
            
            # Query principal com joins para buscar dados relacionados
            query = f'''SELECT r.*, c.nome as cliente_nome, c.telefone as cliente_telefone,
                              rest.nome as restaurante_nome, m.numero as mesa_numero
                       FROM reservas r 
                       JOIN clientes c ON r.cliente_id = c.id
                       JOIN restaurantes rest ON r.restaurante_id = rest.id 
                       LEFT JOIN mesas m ON r.mesa_id = m.id
                       {where_clause}
                       ORDER BY {order_column} {direction}
                       LIMIT ? OFFSET ?'''
            params.extend([per_page, offset])
            reservas = conn.execute(query, params).fetchall()
            
            # Query para contar total de registros
            count_query = f'''SELECT COUNT(*) FROM reservas r 
                             JOIN clientes c ON r.cliente_id = c.id
                             JOIN restaurantes rest ON r.restaurante_id = rest.id 
                             {where_clause}'''
            total = conn.execute(count_query, params[:len(params)-2]).fetchone()[0]
        return [dict(reserva) for reserva in reservas], total

    @staticmethod
    def get_by_id(id):
        """Busca uma reserva específica pelo ID com dados relacionados"""
        with get_db() as conn:
            reserva = conn.execute('''SELECT r.*, c.nome as cliente_nome, c.telefone as cliente_telefone, c.email as cliente_email,
                                            rest.nome as restaurante_nome, m.numero as mesa_numero
                                     FROM reservas r 
                                     JOIN clientes c ON r.cliente_id = c.id
                                     JOIN restaurantes rest ON r.restaurante_id = rest.id 
                                     LEFT JOIN mesas m ON r.mesa_id = m.id
                                     WHERE r.id = ?''', (id,)).fetchone()
        return dict(reserva) if reserva else None

    @staticmethod
    def create(cliente_id, restaurante_id, data_reserva, hora_reserva, numero_pessoas, mesa_id=None, observacoes=None):
        """Cria uma nova reserva no sistema"""
        reserva_id = str(uuid.uuid4())
        with get_db() as conn:
            conn.execute('''INSERT INTO reservas 
                           (id, cliente_id, restaurante_id, data_reserva, hora_reserva, 
                            numero_pessoas, mesa_id, observacoes) 
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                        (reserva_id, cliente_id, restaurante_id, data_reserva, hora_reserva, 
                         numero_pessoas, mesa_id, observacoes))
            conn.commit()
            return reserva_id

    @staticmethod
    def update(id, cliente_id, restaurante_id, data_reserva, hora_reserva, numero_pessoas, mesa_id=None, observacoes=None, status='confirmada'):
        """Atualiza uma reserva existente"""
        with get_db() as conn:
            conn.execute('''UPDATE reservas 
                           SET cliente_id = ?, restaurante_id = ?, data_reserva = ?, 
                               hora_reserva = ?, numero_pessoas = ?, mesa_id = ?, 
                               observacoes = ?, status = ?, updated_at = CURRENT_TIMESTAMP
                           WHERE id = ?''',
                        (cliente_id, restaurante_id, data_reserva, hora_reserva, 
                         numero_pessoas, mesa_id, observacoes, status, id))
            conn.commit()

    @staticmethod
    def cancel(id):
        """Cancela uma reserva (altera status para cancelada)"""
        with get_db() as conn:
            conn.execute('UPDATE reservas SET status = "cancelada", updated_at = CURRENT_TIMESTAMP WHERE id = ?', (id,))
            conn.commit()
            
    @staticmethod
    def finish(id):
        """Finaliza uma reserva (altera status para finalizada)"""
        with get_db() as conn:
            conn.execute('UPDATE reservas SET status = "finalizada", updated_at = CURRENT_TIMESTAMP WHERE id = ?', (id,))
            conn.commit()

    @staticmethod
    def delete(id):
        """Remove uma reserva do sistema (apenas para casos extremos)"""
        with get_db() as conn:
            conn.execute('DELETE FROM reservas WHERE id = ?', (id,))
            conn.commit()
            
    @staticmethod
    def get_reservas_by_date(restaurante_id, data_reserva):
        """Busca todas as reservas de um restaurante em uma data específica"""
        with get_db() as conn:
            reservas = conn.execute('''SELECT r.*, c.nome as cliente_nome, c.telefone as cliente_telefone,
                                             m.numero as mesa_numero
                                      FROM reservas r 
                                      JOIN clientes c ON r.cliente_id = c.id
                                      LEFT JOIN mesas m ON r.mesa_id = m.id
                                      WHERE r.restaurante_id = ? AND r.data_reserva = ? AND r.status = 'confirmada'
                                      ORDER BY r.hora_reserva''', (restaurante_id, data_reserva)).fetchall()
        return [dict(reserva) for reserva in reservas]
    
    @staticmethod
    def check_availability(restaurante_id, data_reserva, hora_reserva, numero_pessoas):
        """Verifica se há disponibilidade para uma nova reserva"""
        from models.restaurante import Restaurante
        
        # Verifica capacidade disponível do restaurante
        capacidade_disponivel = Restaurante.get_available_capacity(restaurante_id, data_reserva, hora_reserva)
        
        return capacidade_disponivel >= numero_pessoas
    
    @staticmethod
    def get_stats_restaurante(restaurante_id):
        """Retorna estatísticas do restaurante"""
        from datetime import date, datetime
        
        hoje = date.today()
        primeiro_dia_mes = hoje.replace(day=1)
        
        with get_db() as conn:
            # Reservas hoje
            reservas_hoje = conn.execute('''
                SELECT COUNT(*) FROM reservas 
                WHERE restaurante_id = ? AND data_reserva = ? AND status = 'confirmada'
            ''', (restaurante_id, hoje.strftime('%Y-%m-%d'))).fetchone()[0]
            
            # Reservas este mês
            reservas_mes = conn.execute('''
                SELECT COUNT(*) FROM reservas 
                WHERE restaurante_id = ? AND data_reserva >= ? AND status = 'confirmada'
            ''', (restaurante_id, primeiro_dia_mes.strftime('%Y-%m-%d'))).fetchone()[0]
            
            # Pessoas reservadas hoje
            pessoas_hoje = conn.execute('''
                SELECT COALESCE(SUM(numero_pessoas), 0) FROM reservas 
                WHERE restaurante_id = ? AND data_reserva = ? AND status = 'confirmada'
            ''', (restaurante_id, hoje.strftime('%Y-%m-%d'))).fetchone()[0]
            
            # Capacidade total do restaurante
            capacidade = conn.execute(
                'SELECT capacidade_total FROM restaurantes WHERE id = ?', 
                (restaurante_id,)
            ).fetchone()[0]
            
            # Taxa de ocupação hoje
            taxa_ocupacao = round((pessoas_hoje / capacidade * 100), 1) if capacidade > 0 else 0
            
        return {
            'reservas_hoje': reservas_hoje,
            'reservas_mes': reservas_mes,
            'taxa_ocupacao': taxa_ocupacao,
            'pessoas_hoje': pessoas_hoje,
            'capacidade_total': capacidade
        }
