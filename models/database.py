import sqlite3
from contextlib import contextmanager
from datetime import datetime

DATABASE = 'restaurant_reservations.db'

@contextmanager
def get_db():
    """Gerenciador de contexto para conexão com banco de dados SQLite"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Permite acesso por nome da coluna
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Inicializa o banco de dados criando todas as tabelas necessárias"""
    with get_db() as conn:
        # Tabela de restaurantes
        conn.execute('''
            CREATE TABLE IF NOT EXISTS restaurantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                endereco TEXT NOT NULL,
                telefone TEXT NOT NULL,
                email TEXT,
                capacidade_total INTEGER NOT NULL DEFAULT 50,
                horario_abertura TEXT NOT NULL DEFAULT '11:00',
                horario_fechamento TEXT NOT NULL DEFAULT '23:00',
                descricao TEXT,
                ativo BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de mesas
        conn.execute('''
            CREATE TABLE IF NOT EXISTS mesas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero INTEGER NOT NULL,
                capacidade INTEGER NOT NULL,
                restaurante_id INTEGER NOT NULL,
                ativa BOOLEAN DEFAULT 1,
                FOREIGN KEY (restaurante_id) REFERENCES restaurantes (id) ON DELETE CASCADE,
                UNIQUE(numero, restaurante_id)
            )
        ''')
        
        # Tabela de clientes
        conn.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                telefone TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de reservas
        conn.execute('''
            CREATE TABLE IF NOT EXISTS reservas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                restaurante_id INTEGER NOT NULL,
                mesa_id INTEGER,
                data_reserva DATE NOT NULL,
                hora_reserva TIME NOT NULL,
                numero_pessoas INTEGER NOT NULL,
                status TEXT DEFAULT 'confirmada' CHECK(status IN ('confirmada', 'cancelada', 'finalizada')),
                observacoes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id) ON DELETE CASCADE,
                FOREIGN KEY (restaurante_id) REFERENCES restaurantes (id) ON DELETE CASCADE,
                FOREIGN KEY (mesa_id) REFERENCES mesas (id) ON DELETE SET NULL
            )
        ''')
        
        conn.commit()
        print("Banco de dados inicializado com sucesso!")
