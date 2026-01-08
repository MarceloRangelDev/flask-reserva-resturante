#!/usr/bin/env python3
"""
Exemplo de uso do sistema com UUIDs e avatares
Execute após a migração para testar as novas funcionalidades
"""

from models.database import init_db
from models.usuario import Usuario
from models.restaurante import Restaurante
from models.cliente import Cliente
from models.reserva import Reserva

def test_system():
    """Testa as funcionalidades do sistema"""
    print("🧪 Testando sistema com UUIDs e avatares...")
    
    # Inicializar banco
    init_db()
    
    # Testar criação de usuário
    print("\n👤 Testando criação de usuário...")
    try:
        user_id = Usuario.create("João Silva", "joao@teste.com", "12345678901", "senha123")
        print(f"✅ Usuário criado com UUID: {user_id}")
        
        # Testar avatar
        avatar_b64 = Usuario.get_avatar_base64(user_id)
        if avatar_b64:
            print("✅ Avatar gerado automaticamente")
        else:
            print("❌ Erro ao gerar avatar")
    except Exception as e:
        print(f"❌ Erro ao criar usuário: {e}")
    
    # Testar criação de restaurante
    print("\n🍽️ Testando criação de restaurante...")
    try:
        rest_id = Restaurante.create("Restaurante Teste", "Rua Teste, 123", "(11) 99999-9999", "teste@restaurante.com")
        print(f"✅ Restaurante criado com UUID: {rest_id}")
        
        # Testar avatar
        avatar_b64 = Restaurante.get_avatar_base64(rest_id)
        if avatar_b64:
            print("✅ Avatar gerado automaticamente")
        else:
            print("❌ Erro ao gerar avatar")
    except Exception as e:
        print(f"❌ Erro ao criar restaurante: {e}")
    
    # Testar criação de cliente
    print("\n👥 Testando criação de cliente...")
    try:
        client_id = Cliente.create("Maria Santos", "(11) 88888-8888", "maria@teste.com")
        print(f"✅ Cliente criado com UUID: {client_id}")
    except Exception as e:
        print(f"❌ Erro ao criar cliente: {e}")
    
    # Testar criação de reserva
    print("\n📅 Testando criação de reserva...")
    try:
        reserva_id = Reserva.create(client_id, rest_id, "2024-12-31", "19:00", 4)
        print(f"✅ Reserva criada com UUID: {reserva_id}")
    except Exception as e:
        print(f"❌ Erro ao criar reserva: {e}")
    
    print("\n🎉 Teste concluído!")

if __name__ == "__main__":
    test_system()