from models.database import get_db, generate_default_avatar
import uuid
import base64

class Restaurante:
    """Modelo para gerenciar restaurantes no sistema"""
    
    @staticmethod
    def get_all(page=1, per_page=10, search=''):
        """Busca todos os restaurantes com paginação e filtro de pesquisa"""
        offset = (page - 1) * per_page
        with get_db() as conn:
            # Query para buscar restaurantes com filtro de nome ou endereço
            query = '''SELECT * FROM restaurantes 
                      WHERE (nome LIKE ? OR endereco LIKE ?) AND ativo = 1 
                      ORDER BY nome 
                      LIMIT ? OFFSET ?'''
            restaurantes = conn.execute(query, (f'%{search}%', f'%{search}%', per_page, offset)).fetchall()
            
            # Conta total de registros para paginação
            total = conn.execute('''SELECT COUNT(*) FROM restaurantes 
                                   WHERE (nome LIKE ? OR endereco LIKE ?) AND ativo = 1''', 
                               (f'%{search}%', f'%{search}%')).fetchone()[0]
        return [dict(restaurante) for restaurante in restaurantes], total

    @staticmethod
    def get_by_id(id):
        """Busca um restaurante específico pelo ID"""
        with get_db() as conn:
            restaurante = conn.execute('SELECT * FROM restaurantes WHERE id = ? AND ativo = 1', (id,)).fetchone()
        return dict(restaurante) if restaurante else None

    @staticmethod
    def create(nome, endereco, telefone, email=None, capacidade_total=50, 
              horario_abertura='11:00', horario_fechamento='23:00', descricao=None):
        """Cria um novo restaurante no sistema"""
        restaurante_id = str(uuid.uuid4())
        avatar_blob = generate_default_avatar(nome)
        
        with get_db() as conn:
            conn.execute('''INSERT INTO restaurantes 
                           (id, nome, endereco, telefone, email, capacidade_total, 
                            horario_abertura, horario_fechamento, descricao, avatar) 
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                        (restaurante_id, nome, endereco, telefone, email, capacidade_total, 
                         horario_abertura, horario_fechamento, descricao, avatar_blob))
            conn.commit()
            return restaurante_id

    @staticmethod
    def update(id, nome, endereco, telefone, email=None, capacidade_total=50,
              horario_abertura='11:00', horario_fechamento='23:00', descricao=None):
        """Atualiza os dados de um restaurante existente"""
        with get_db() as conn:
            conn.execute('''UPDATE restaurantes 
                           SET nome = ?, endereco = ?, telefone = ?, email = ?, 
                               capacidade_total = ?, horario_abertura = ?, 
                               horario_fechamento = ?, descricao = ? 
                           WHERE id = ?''',
                        (nome, endereco, telefone, email, capacidade_total,
                         horario_abertura, horario_fechamento, descricao, id))
            conn.commit()

    @staticmethod
    def delete(id):
        """Desativa um restaurante (soft delete)"""
        with get_db() as conn:
            conn.execute('UPDATE restaurantes SET ativo = 0 WHERE id = ?', (id,))
            conn.commit()
            
    @staticmethod
    def get_available_capacity(restaurante_id, data_reserva, hora_reserva):
        """Calcula a capacidade disponível do restaurante em uma data/hora específica"""
        with get_db() as conn:
            # Busca capacidade total do restaurante
            capacidade_total = conn.execute(
                'SELECT capacidade_total FROM restaurantes WHERE id = ?', 
                (restaurante_id,)
            ).fetchone()[0]
            
            # Soma pessoas já reservadas para a mesma data/hora
            reservas_existentes = conn.execute('''
                SELECT COALESCE(SUM(numero_pessoas), 0) as total_reservado
                FROM reservas 
                WHERE restaurante_id = ? AND data_reserva = ? AND hora_reserva = ? 
                AND status = 'confirmada'
            ''', (restaurante_id, data_reserva, hora_reserva)).fetchone()[0]
            
            return capacidade_total - reservas_existentes
    
    @staticmethod
    def get_avatar_base64(restaurante_id):
        """Retorna avatar do restaurante em base64"""
        with get_db() as conn:
            result = conn.execute('SELECT avatar FROM restaurantes WHERE id = ?', (restaurante_id,)).fetchone()
            if result and result['avatar']:
                return base64.b64encode(result['avatar']).decode('utf-8')
        return None
    
    @staticmethod
    def update_avatar(restaurante_id, avatar_blob):
        """Atualiza avatar do restaurante"""
        with get_db() as conn:
            conn.execute('UPDATE restaurantes SET avatar = ? WHERE id = ?', (avatar_blob, restaurante_id))
            conn.commit()
        return True
