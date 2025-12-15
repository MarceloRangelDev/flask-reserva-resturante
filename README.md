# Sistema de Reservas de Restaurante

Sistema web para gerenciamento de reservas de restaurantes desenvolvido em Flask.

## Pré-requisitos

- Python 3.7 ou superior
- pip (gerenciador de pacotes do Python)

## Como executar o projeto

### 1. Verificar se o Python está instalado
Abra o terminal/prompt de comando e digite:
```bash
python --version
```
Se não estiver instalado, baixe em: https://python.org

### 2. Navegar até a pasta do projeto
```bash
cd c:\xampp\htdocs\projeto\Python\flask\restaurant-reservation-project
```

### 3. Instalar as dependências do projeto

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4. Executar o projeto
```bash
python app.py
```

### 5. Acessar o sistema
Abra seu navegador e acesse:
```
http://localhost:5001
```

## Funcionalidades

- **Gerenciamento de Lojas/Restaurantes**: Cadastro, edição e listagem
- **Gerenciamento de Reservas**: Criar, editar e cancelar reservas
- **Gerenciamento de Clientes**: Cadastro de clientes
- **Gerenciamento de Mesas**: Controle de mesas disponíveis

## Estrutura do Projeto

```
restaurant-reservation-project/
├── app.py                 # Arquivo principal
├── models/               # Modelos de dados
│   ├── database.py       # Configuração do banco
│   ├── reserva.py        # Modelo de reservas
│   ├── cliente.py        # Modelo de clientes
│   └── restaurante.py    # Modelo de restaurantes
├── controllers/          # Controladores
├── routes/              # Rotas da aplicação
└── templates/           # Templates HTML
```

## Solução de Problemas

**Erro "ModuleNotFoundError":**
```bash
pip install flask
```

**Porta 5001 ocupada:**
- Altere a porta no arquivo `app.py` na linha `app.run(debug=True, port=5001)`

**Banco de dados não criado:**
- O banco SQLite é criado automaticamente na primeira execução

## Parar o servidor
Pressione `Ctrl + C` no terminal onde o servidor está rodando.