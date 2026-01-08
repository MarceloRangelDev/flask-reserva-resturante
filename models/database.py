import sqlite3
from contextlib import contextmanager
from datetime import datetime
import uuid
import base64

DATABASE = 'restaurant_reservations.db'

def generate_default_avatar(name, size=200):
    """Gera um avatar padrão simples (fallback sem Pillow)"""
    # Fallback simples - retorna None para usar iniciais no template
    return None

# Tente importar Pillow, se disponível
try:
    from PIL import Image, ImageDraw
    from io import BytesIO
    
    def generate_default_avatar(name, size=200):
        """Gera um avatar padrão com as iniciais do nome"""
        # Pegar as iniciais
        initials = ''.join([word[0].upper() for word in name.split()[:2]])
        if not initials:
            initials = 'U'
        
        # Criar imagem
        img = Image.new('RGB', (size, size), color='#4F46E5')
        draw = ImageDraw.Draw(img)
        
        # Calcular posição do texto
        font_size = size // 3
        bbox = draw.textbbox((0, 0), initials)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size - text_width) // 2
        y = (size - text_height) // 2
        
        # Desenhar texto
        draw.text((x, y), initials, fill='white')
        
        # Converter para blob
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        return buffer.getvalue()
except ImportError:
    pass  # Usar fallback simples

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
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                nome TEXT NOT NULL,
                endereco TEXT NOT NULL,
                telefone TEXT NOT NULL,
                email TEXT,
                capacidade_total INTEGER NOT NULL DEFAULT 50,
                horario_abertura TEXT NOT NULL DEFAULT '11:00',
                horario_fechamento TEXT NOT NULL DEFAULT '23:00',
                descricao TEXT,
                avatar BLOB,
                ativo BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de mesas
        conn.execute('''
            CREATE TABLE IF NOT EXISTS mesas (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                numero INTEGER NOT NULL,
                capacidade INTEGER NOT NULL,
                restaurante_id TEXT NOT NULL,
                ativa BOOLEAN DEFAULT 1,
                FOREIGN KEY (restaurante_id) REFERENCES restaurantes (id) ON DELETE CASCADE,
                UNIQUE(numero, restaurante_id)
            )
        ''')
        
        # Tabela de clientes
        conn.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                nome TEXT NOT NULL,
                telefone TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabela de reservas
        conn.execute('''
            CREATE TABLE IF NOT EXISTS reservas (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                cliente_id TEXT NOT NULL,
                restaurante_id TEXT NOT NULL,
                mesa_id TEXT,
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
        
        # Tabela de usuários para autenticação
        conn.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
                nome TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                cpf TEXT UNIQUE NOT NULL,
                senha_hash TEXT NOT NULL,
                avatar BLOB,
                ativo BOOLEAN DEFAULT 1,
                is_admin BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Criar usuário admin padrão se não existir
        admin_exists = conn.execute('SELECT COUNT(*) FROM usuarios WHERE email = ?', ('admin@restaurant.com',)).fetchone()[0]
        if admin_exists == 0:
            import bcrypt
            admin_id = str(uuid.uuid4())
            senha_hash = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
            avatar_blob = generate_default_avatar('Administrador')
            conn.execute('''
                INSERT INTO usuarios (id, nome, email, cpf, senha_hash, avatar, is_admin) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (admin_id, 'Administrador', 'admin@restaurant.com', '11111111111', senha_hash, avatar_blob, True))
            print("Usuário administrador criado: admin@restaurant.com / admin123")
        
        conn.commit()
        print("Banco de dados inicializado com sucesso!")
