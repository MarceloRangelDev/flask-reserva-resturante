from models.database import get_db
import uuid

class Cliente:
    """Modelo para gerenciar clientes do sistema de reservas"""
    
    @staticmethod
    def get_all(page=1, per_page=10, search=''):
        """Busca todos os clientes com paginação e filtro de pesquisa"""
        offset = (page - 1) * per_page
        with get_db() as conn:
            # Query para buscar clientes com filtro de nome, telefone ou email
            query = '''SELECT * FROM clientes 
                      WHERE nome LIKE ? OR telefone LIKE ? OR email LIKE ?
                      ORDER BY nome 
                      LIMIT ? OFFSET ?'''
            clientes = conn.execute(query, (f'%{search}%', f'%{search}%', f'%{search}%', per_page, offset)).fetchall()
            
            # Conta total de registros para paginação
            total = conn.execute('''SELECT COUNT(*) FROM clientes 
                                   WHERE nome LIKE ? OR telefone LIKE ? OR email LIKE ?''', 
                               (f'%{search}%', f'%{search}%', f'%{search}%')).fetchone()[0]
        return [dict(cliente) for cliente in clientes], total

    @staticmethod
    def get_by_id(id):
        """Busca um cliente específico pelo ID"""
        with get_db() as conn:
            cliente = conn.execute('SELECT * FROM clientes WHERE id = ?', (id,)).fetchone()
        return dict(cliente) if cliente else None
    
    @staticmethod
    def get_by_telefone(telefone):
        """Busca um cliente pelo número de telefone"""
        with get_db() as conn:
            cliente = conn.execute('SELECT * FROM clientes WHERE telefone = ?', (telefone,)).fetchone()
        return dict(cliente) if cliente else None

    @staticmethod
    def create(nome, telefone, email=None):
        """Cria um novo cliente no sistema"""
        cliente_id = str(uuid.uuid4())
        with get_db() as conn:
            conn.execute('INSERT INTO clientes (id, nome, telefone, email) VALUES (?, ?, ?, ?)',
                        (cliente_id, nome, telefone, email))
            conn.commit()
            return cliente_id

    @staticmethod
    def update(id, nome, telefone, email=None):
        """Atualiza os dados de um cliente existente"""
        with get_db() as conn:
            conn.execute('UPDATE clientes SET nome = ?, telefone = ?, email = ? WHERE id = ?',
                        (nome, telefone, email, id))
            conn.commit()

    @staticmethod
    def delete(id):
        """Remove um cliente do sistema"""
        with get_db() as conn:
            conn.execute('DELETE FROM clientes WHERE id = ?', (id,))
            conn.commit()
            
    @staticmethod
    def get_reservas_cliente(cliente_id):
        """Busca todas as reservas de um cliente específico"""
        with get_db() as conn:
            reservas = conn.execute('''
                SELECT r.*, rest.nome as restaurante_nome 
                FROM reservas r
                JOIN restaurantes rest ON r.restaurante_id = rest.id
                WHERE r.cliente_id = ?
                ORDER BY r.data_reserva DESC, r.hora_reserva DESC
            ''', (cliente_id,)).fetchall()
        return [dict(reserva) for reserva in reservas]