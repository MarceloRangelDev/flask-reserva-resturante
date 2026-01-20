# Sistema de Reservas de Restaurante

Sistema web completo para gerenciamento de reservas de restaurantes desenvolvido em Flask com autenticação JWT, interface moderna usando Tailwind CSS e validações robustas.

## 🚀 Características Principais

- **Autenticação JWT**: Sistema seguro de login com tokens
- **Interface Moderna**: Design responsivo com Tailwind CSS
- **Avatares Automáticos**: Geração automática de avatares para usuários e restaurantes
- **UUIDs**: Identificadores únicos para maior segurança
- **Validações Completas**: Validação de CPF, email, senhas e todos os inputs
- **Recuperação de Senha**: Sistema simples usando CPF
- **Gestão Completa**: Restaurantes, clientes, reservas e mesas
- **Proteção de Rotas**: Todas as páginas protegidas por autenticação

## 📋 Pré-requisitos

- Python 3.7 ou superior
- pip (gerenciador de pacotes do Python)
- Navegador web moderno

## 🛠️ Como executar o projeto (Passo a passo para leigos)

### Passo 1: Verificar se o Python está instalado
1. Pressione `Windows + R`
2. Digite `cmd` e pressione Enter
3. No terminal que abrir, digite:
```bash
python --version
```
4. Se aparecer uma versão (ex: Python 3.9.0), pule para o Passo 3
5. Se der erro, vá para o Passo 2

### Passo 2: Instalar o Python (se necessário)
1. Acesse: https://python.org
2. Clique em "Download Python" (versão mais recente)
3. Execute o arquivo baixado
4. **IMPORTANTE**: Marque a opção "Add Python to PATH" durante a instalação
5. Clique em "Install Now"
6. Após a instalação, reinicie o computador
7. Repita o Passo 1 para confirmar

### Passo 3: Baixar e preparar o projeto
1. Baixe o projeto ou clone do repositório
2. Extraia os arquivos em uma pasta (ex: `C:\Projetos\restaurant-reservation`)
3. Abra o terminal/prompt de comando
4. Navegue até a pasta do projeto:
```bash
cd C:\Projetos\restaurant-reservation
```

### Passo 4: Criar ambiente virtual e instalar dependências
1. No terminal, execute os comandos abaixo **um por vez**:

```bash
# Criar ambiente virtual
python -m venv .venv
```

```bash
# Ativar ambiente virtual (Windows)
.venv\Scripts\activate
```

# Como usar pip freeze
Abra o terminal ou prompt de comando no seu ambiente virtual.
Execute o comando:
Para ver a lista: `pip freeze`
Para salvar em um arquivo (prática recomendada): 
```bash
pip freeze > requirements.txt
```
Para instalar a partir do arquivo: 
```bash
pip install -r requirements.txt
```

```bash
# Instalar depfrom app import create_app, db
from app.models import User, Vehicle, Infraction, InfractionType, InfractionStatus
from datetime import datetime, timedelta
from decimal import Decimal

app = create_app()

with app.app_context():
    # 1. Buscar veículo existente
    vehicle = Vehicle.query.filter_by(plate='ABC1234').first()
    if not vehicle:
        print("❌ Crie um veículo primeiro!")
    else:
        # 2. Criar infração
        infraction = Infraction(
            auto_number='AIT1234567890',
            vehicle_plate=vehicle.plate,
            infraction_code='574-10',  # Avançar sinal vermelho
            infraction_type=InfractionType.GRAVISSIMA,
            description='Avançar o sinal vermelho do semáforo',
            location='Av. Paulista, 1000 - São Paulo/SP',
            date_occurred=datetime.utcnow() - timedelta(days=10),
            date_notified=datetime.utcnow() - timedelta(days=5),
            date_due=datetime.utcnow() + timedelta(days=55),  # 60 dias após notificação
            original_value=Decimal('293.47'),  # Valor real CTB
            points=7  # Gravíssima
        )

        # Calcular desconto
        infraction.discounted_value = infraction.calculate_discount()

        db.session.add(infraction)
        db.session.commit()

        print(f"✅ Infração criada: {infraction.auto_number}")
        print(f"   Veículo: {infraction.vehicle_plate}")
        print(f"   Tipo: {infraction.infraction_type.value}")
        print(f"   Valor original: R$ {infraction.original_value}")
        print(f"   Valor com desconto: R$ {infraction.discounted_value}")

        # 3. Testar métodos
        print(f"\n🔍 Testes:")
        print(f"   Desconto válido? {infraction.is_discount_valid()}")
        print(f"   Vencida? {infraction.is_overdue()}")
        print(f"   Dias até vencimento: {infraction.days_until_deadline()}")
        print(f"   Valor a pagar: R$ {infraction.get_applicable_value()}")
        print(f"   Pontos CNH: {infraction.points}")

        # 4. Testar to_dict()
        print(f"\n📄 to_dict():")
        import json
        print(json.dumps(infraction.to_dict(include_vehicle=True), indent=2, ensure_ascii=False))

        # 5. Testar relacionamento reverso
        print(f"\n🚗 Infrações do veículo {vehicle.plate}:")
        for inf in vehicle.infractions:
            print(f"   - {inf.auto_number}: {inf.description[:50]}...")

        # 6. Testar marcar como pago
        print(f"\n💰 Testando pagamento:")
        infraction.mark_as_paid(receipt='COMPROVANTE-12345')
        db.session.commit()
        print(f"   Status: {infraction.status.value}")
        print(f"   Data pagamento: {infraction.payment_date}")
        print(f"   Comprovante: {infraction.payment_receipt}")

        print("\n🎉 Todos os testes passaram!")endências
pip install -r requirements.txt
```

### Passo 5: Executar o projeto
```bash
python app.py
```

### Passo 6: Acessar o sistema
1. Abra seu navegador (Chrome, Firefox, Edge)
2. Digite na barra de endereços:
```
http://localhost:5001
```
3. Pressione Enter

### Passo 7: Fazer login
**Usuário administrador padrão:**
- **Email**: admin@restaurant.com
- **Senha**: admin123

## 🔐 Sistema de Autenticação

### Funcionalidades de Segurança:
- **Login seguro** com JWT tokens
- **Cadastro de usuários** com validação completa
- **Recuperação de senha** usando CPF
- **Validação de CPF** com algoritmo oficial
- **Senhas criptografadas** com bcrypt
- **Sessões seguras** com expiração automática

### Validações Implementadas:
- **CPF**: Validação completa com dígitos verificadores
- **Email**: Formato válido obrigatório
- **Senhas**: Mínimo 6 caracteres, pelo menos 1 letra e 1 número
- **Telefones**: Máscara automática
- **Campos obrigatórios**: Validação client-side e server-side

## 📱 Funcionalidades do Sistema

### 🎆 Avatares Automáticos
- Geração automática de avatares com iniciais
- Armazenamento em formato BLOB no banco
- Fallback para iniciais em círculo colorido
- URLs dedicadas: `/avatar/user/<id>` e `/avatar/restaurant/<id>`

### 🆔 Identificadores Únicos (UUIDs)
- Todos os registros usam UUIDs em vez de IDs sequenciais
- Maior segurança e imprevisibilidade
- Compatibilidade com APIs externas
- Formato: `550e8400-e29b-41d4-a716-446655440000`

### 🏪 Gerenciamento de Restaurantes
- Cadastro completo com horários de funcionamento
- Controle de capacidade total
- Informações de contato e descrição
- Ativação/desativação de restaurantes

### 👥 Gerenciamento de Clientes
- Cadastro com CPF, nome, telefone e email
- Histórico de reservas por cliente
- Busca e filtros avançados

### 📅 Sistema de Reservas
- Reservas em tempo real
- Controle de disponibilidade automático
- Status de reservas (confirmada, cancelada, finalizada)
- Associação com mesas específicas
- Validação de conflitos de horário

### 🪑 Gerenciamento de Mesas
- Cadastro de mesas por restaurante
- Controle de capacidade por mesa
- Verificação de disponibilidade
- Numeração única por restaurante

## 📁 Estrutura do Projeto

```
restaurant-reservation-project/
├── app.py                    # Aplicação principal com JWT
├── auth.py                   # Sistema de autenticação
├── requirements.txt          # Dependências do projeto
├── models/                   # Modelos de dados
│   ├── database.py          # Configuração do banco SQLite
│   ├── usuario.py           # Modelo de usuários
│   ├── restaurante.py       # Modelo de restaurantes
│   ├── cliente.py           # Modelo de clientes
│   ├── mesa.py              # Modelo de mesas
│   └── reserva.py           # Modelo de reservas
├── routes/                   # Rotas protegidas
│   ├── auth_routes.py       # Rotas de autenticação
│   ├── restaurante_routes.py # Rotas de restaurantes
│   ├── cliente_routes.py    # Rotas de clientes
│   └── reserva_routes.py    # Rotas de reservas
├── templates/               # Templates HTML com Tailwind
│   ├── base.html           # Template base responsivo
│   ├── dashboard.html      # Dashboard principal
│   ├── auth/               # Templates de autenticação
│   │   ├── login.html      # Página de login
│   │   ├── register.html   # Página de cadastro
│   │   ├── forgot_password.html # Recuperação de senha
│   │   ├── profile.html    # Perfil do usuário
│   │   └── change_password.html # Alterar senha
│   ├── restaurantes/       # Templates de restaurantes
│   ├── clientes/          # Templates de clientes
│   └── reservas/          # Templates de reservas
└── static/                 # Arquivos estáticos
    ├── css/               # Estilos customizados
    └── js/                # Scripts JavaScript
```

## 🔧 Solução de Problemas Comuns

### Erro "ModuleNotFoundError"
```bash
# Ativar ambiente virtual primeiro
.venv\Scripts\activate
# Depois instalar dependências
pip install -r requirements.txt
```

## 🔑 2. Como gerar um JWT_SECRET seguro
### Opção 1 — Gerar no terminal (Linux / macOS / WSL)
```bash
openssl rand -base64 64
```

Isso gera algo como:
```bash
M0FGQm5EYWxjRUVEM0o0OUpzZVZ4dUtFTn... (bem longo)
```

Copie esse valor e cole no `.env`:
```bash
JWT_SECRET=M0FGQm5EYWxjRUVEM0o0OUpzZVZ4dUtFTn...
```

### Erro "Porta 5001 ocupada"
1. Feche outros programas que possam usar a porta
2. Ou altere a porta no arquivo `app.py`:
```python
app.run(debug=True, port=5002)  # Mude para 5002 ou outra porta
```

### Erro "Banco de dados não encontrado"
- O banco SQLite é criado automaticamente na primeira execução
- Se persistir, delete o arquivo `restaurant_reservations.db` e execute novamente

### Problemas com ambiente virtual
```bash
# Deletar ambiente virtual
rmdir /s .venv
# Criar novamente
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Esqueci a senha do admin
1. Delete o arquivo `restaurant_reservations.db`
2. Execute `python app.py` novamente
3. Um novo usuário admin será criado automaticamente

## 🚪 Como parar o servidor
1. No terminal onde o servidor está rodando
2. Pressione `Ctrl + C`
3. Digite `deactivate` para sair do ambiente virtual

## 📞 Dados de Teste

**Usuário Administrador:**
- Email: admin@restaurant.com
- Senha: admin123
- CPF: 000.000.000-00

## 🔒 Segurança

- Todas as senhas são criptografadas com bcrypt
- Tokens JWT com expiração configurável
- Validação de entrada em todos os formulários
- Proteção contra ataques de injeção SQL
- Sanitização de dados de entrada

## 🔧 Tecnologias Utilizadas

- **Backend**: Flask (Python)
- **Autenticação**: JWT (JSON Web Tokens)
- **Banco de Dados**: SQLite com UUIDs
- **Avatares**: Pillow (PIL) para geração de imagens
- **Frontend**: HTML5, Tailwind CSS, JavaScript
- **Criptografia**: bcrypt
- **Validações**: Python + JavaScript
- **Identificadores**: UUIDs para segurança

---

**Desenvolvido com ❤️ para facilitar o gerenciamento de reservas de restaurantes**