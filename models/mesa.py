from models.database import get_db
import uuid

class Mesa:
    """Modelo para gerenciar mesas dos restaurantes"""
    
    @staticmethod
    def get_all_by_restaurante(restaurante_id):
        """Busca todas as mesas de um restaurante específico"""
        with get_db() as conn:
            mesas = conn.execute('''SELECT * FROM mesas 
                                   WHERE restaurante_id = ? AND ativa = 1 
                                   ORDER BY numero''', (restaurante_id,)).fetchall()
        return [dict(mesa) for mesa in mesas]

    @staticmethod
    def get_by_id(id):
        """Busca uma mesa específica pelo ID"""
        with get_db() as conn:
            mesa = conn.execute('SELECT * FROM mesas WHERE id = ? AND ativa = 1', (id,)).fetchone()
        return dict(mesa) if mesa else None

    @staticmethod
    def create(numero, capacidade, restaurante_id):
        """Cria uma nova mesa para um restaurante"""
        mesa_id = str(uuid.uuid4())
        with get_db() as conn:
            try:
                conn.execute('INSERT INTO mesas (id, numero, capacidade, restaurante_id) VALUES (?, ?, ?, ?)',
                            (mesa_id, numero, capacidade, restaurante_id))
                conn.commit()
                return mesa_id
            except Exception as e:
                # Trata erro de mesa duplicada (mesmo número no mesmo restaurante)
                if "UNIQUE constraint failed" in str(e):
                    raise ValueError(f"Já existe uma mesa com o número {numero} neste restaurante")
                raise e

    @staticmethod
    def update(id, numero, capacidade):
        """Atualiza os dados de uma mesa existente"""
        with get_db() as conn:
            conn.execute('UPDATE mesas SET numero = ?, capacidade = ? WHERE id = ?',
                        (numero, capacidade, id))
            conn.commit()

    @staticmethod
    def delete(id):
        """Desativa uma mesa (soft delete)"""
        with get_db() as conn:
            conn.execute('UPDATE mesas SET ativa = 0 WHERE id = ?', (id,))
            conn.commit()
            
    @staticmethod
    def get_mesas_disponiveis(restaurante_id, data_reserva, hora_reserva, numero_pessoas):
        """Busca mesas disponíveis para uma reserva específica"""
        with get_db() as conn:
            # Busca mesas que têm capacidade suficiente e não estão reservadas
            mesas = conn.execute('''
                SELECT m.* FROM mesas m
                WHERE m.restaurante_id = ? 
                AND m.capacidade >= ? 
                AND m.ativa = 1
                AND m.id NOT IN (
                    SELECT DISTINCT mesa_id FROM reservas 
                    WHERE restaurante_id = ? 
                    AND data_reserva = ? 
                    AND hora_reserva = ? 
                    AND status = 'confirmada'
                    AND mesa_id IS NOT NULL
                )
                ORDER BY m.capacidade, m.numero
            ''', (restaurante_id, numero_pessoas, restaurante_id, data_reserva, hora_reserva)).fetchall()
        return [dict(mesa) for mesa in mesas]
    
    @staticmethod
    def is_mesa_disponivel(mesa_id, data_reserva, hora_reserva):
        """Verifica se uma mesa específica está disponível em uma data/hora"""
        with get_db() as conn:
            reserva_existente = conn.execute('''
                SELECT COUNT(*) FROM reservas 
                WHERE mesa_id = ? AND data_reserva = ? AND hora_reserva = ? AND status = 'confirmada'
            ''', (mesa_id, data_reserva, hora_reserva)).fetchone()[0]
        return reserva_existente == 0