#!/usr/bin/env python3
"""
Script de migração para converter IDs sequenciais para UUIDs e adicionar avatares
Execute este script ANTES de usar a nova versão do sistema
"""

import sqlite3
import uuid
import os
from models.database import generate_default_avatar

DATABASE = 'restaurant_reservations.db'

def backup_database():
    """Cria backup do banco antes da migração"""
    if os.path.exists(DATABASE):
        backup_name = f"{DATABASE}.backup"
        import shutil
        shutil.copy2(DATABASE, backup_name)
        print(f"Backup criado: {backup_name}")

def migrate_database():
    """Executa a migração do banco de dados"""
    print("Iniciando migração do banco de dados...")
    
    # Criar backup
    backup_database()
    
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    
    try:
        # Desabilitar foreign keys temporariamente
        conn.execute('PRAGMA foreign_keys = OFF')
        
        # Migrar usuários
        print("Migrando usuários...")
        usuarios = conn.execute('SELECT * FROM usuarios').fetchall()
        
        # Criar nova tabela de usuários
        conn.execute('DROP TABLE IF EXISTS usuarios_new')
        conn.execute('''
            CREATE TABLE usuarios_new (
                id TEXT PRIMARY KEY,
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
        
        # Mapear IDs antigos para novos UUIDs
        user_id_map = {}
        for usuario in usuarios:
            new_id = str(uuid.uuid4())
            user_id_map[usuario['id']] = new_id
            avatar_blob = generate_default_avatar(usuario['nome'])
            
            conn.execute('''
                INSERT INTO usuarios_new (id, nome, email, cpf, senha_hash, avatar, ativo, is_admin, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (new_id, usuario['nome'], usuario['email'], usuario['cpf'], 
                  usuario['senha_hash'], avatar_blob, usuario['ativo'], 
                  usuario['is_admin'], usuario['created_at'], usuario['updated_at']))
        
        # Migrar restaurantes
        print("Migrando restaurantes...")
        restaurantes = conn.execute('SELECT * FROM restaurantes').fetchall()
        
        conn.execute('DROP TABLE IF EXISTS restaurantes_new')
        conn.execute('''
            CREATE TABLE restaurantes_new (
                id TEXT PRIMARY KEY,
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
        
        restaurant_id_map = {}
        for restaurante in restaurantes:
            new_id = str(uuid.uuid4())
            restaurant_id_map[restaurante['id']] = new_id
            avatar_blob = generate_default_avatar(restaurante['nome'])
            
            conn.execute('''
                INSERT INTO restaurantes_new (id, nome, endereco, telefone, email, capacidade_total,
                                            horario_abertura, horario_fechamento, descricao, avatar, ativo, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (new_id, restaurante['nome'], restaurante['endereco'], restaurante['telefone'],
                  restaurante['email'], restaurante['capacidade_total'], restaurante['horario_abertura'],
                  restaurante['horario_fechamento'], restaurante['descricao'], avatar_blob,
                  restaurante['ativo'], restaurante['created_at']))
        
        # Migrar clientes
        print("Migrando clientes...")
        clientes = conn.execute('SELECT * FROM clientes').fetchall()
        
        conn.execute('DROP TABLE IF EXISTS clientes_new')
        conn.execute('''
            CREATE TABLE clientes_new (
                id TEXT PRIMARY KEY,
                nome TEXT NOT NULL,
                telefone TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        client_id_map = {}
        for cliente in clientes:
            new_id = str(uuid.uuid4())
            client_id_map[cliente['id']] = new_id
            
            conn.execute('''
                INSERT INTO clientes_new (id, nome, telefone, email, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (new_id, cliente['nome'], cliente['telefone'], cliente['email'], cliente['created_at']))
        
        # Migrar mesas
        print("Migrando mesas...")
        mesas = conn.execute('SELECT * FROM mesas').fetchall()
        
        conn.execute('DROP TABLE IF EXISTS mesas_new')
        conn.execute('''
            CREATE TABLE mesas_new (
                id TEXT PRIMARY KEY,
                numero INTEGER NOT NULL,
                capacidade INTEGER NOT NULL,
                restaurante_id TEXT NOT NULL,
                ativa BOOLEAN DEFAULT 1,
                FOREIGN KEY (restaurante_id) REFERENCES restaurantes (id) ON DELETE CASCADE,
                UNIQUE(numero, restaurante_id)
            )
        ''')
        
        mesa_id_map = {}
        for mesa in mesas:
            new_id = str(uuid.uuid4())
            mesa_id_map[mesa['id']] = new_id
            
            conn.execute('''
                INSERT INTO mesas_new (id, numero, capacidade, restaurante_id, ativa)
                VALUES (?, ?, ?, ?, ?)
            ''', (new_id, mesa['numero'], mesa['capacidade'], 
                  restaurant_id_map[mesa['restaurante_id']], mesa['ativa']))
        
        # Migrar reservas
        print("Migrando reservas...")
        reservas = conn.execute('SELECT * FROM reservas').fetchall()
        
        conn.execute('DROP TABLE IF EXISTS reservas_new')
        conn.execute('''
            CREATE TABLE reservas_new (
                id TEXT PRIMARY KEY,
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
        
        for reserva in reservas:
            new_id = str(uuid.uuid4())
            mesa_id = mesa_id_map.get(reserva['mesa_id']) if reserva['mesa_id'] else None
            
            conn.execute('''
                INSERT INTO reservas_new (id, cliente_id, restaurante_id, mesa_id, data_reserva,
                                        hora_reserva, numero_pessoas, status, observacoes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (new_id, client_id_map[reserva['cliente_id']], restaurant_id_map[reserva['restaurante_id']],
                  mesa_id, reserva['data_reserva'], reserva['hora_reserva'], reserva['numero_pessoas'],
                  reserva['status'], reserva['observacoes'], reserva['created_at'], reserva['updated_at']))
        
        # Substituir tabelas antigas pelas novas
        print("Finalizando migração...")
        conn.execute('DROP TABLE usuarios')
        conn.execute('ALTER TABLE usuarios_new RENAME TO usuarios')
        
        conn.execute('DROP TABLE restaurantes')
        conn.execute('ALTER TABLE restaurantes_new RENAME TO restaurantes')
        
        conn.execute('DROP TABLE clientes')
        conn.execute('ALTER TABLE clientes_new RENAME TO clientes')
        
        conn.execute('DROP TABLE mesas')
        conn.execute('ALTER TABLE mesas_new RENAME TO mesas')
        
        conn.execute('DROP TABLE reservas')
        conn.execute('ALTER TABLE reservas_new RENAME TO reservas')
        
        # Reabilitar foreign keys
        conn.execute('PRAGMA foreign_keys = ON')
        
        conn.commit()
        print("Migração concluída com sucesso!")
        
    except Exception as e:
        print(f"Erro durante a migração: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    if os.path.exists(DATABASE):
        migrate_database()
    else:
        print("Banco de dados não encontrado. Execute o sistema primeiro para criar o banco.")