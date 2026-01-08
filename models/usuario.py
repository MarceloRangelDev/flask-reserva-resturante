from models.database import get_db, generate_default_avatar
import bcrypt
import re
import uuid
import base64

class Usuario:
    """Modelo para gerenciar usuários do sistema"""
    
    @staticmethod
    def validate_email(email):
        """Valida formato do email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_cpf(cpf):
        """Valida formato e dígitos verificadores do CPF"""
        # Remove caracteres não numéricos
        cpf = re.sub(r'[^0-9]', '', cpf)
        
        # Verifica se tem 11 dígitos
        if len(cpf) != 11:
            return False
            
        # Verifica se todos os dígitos são iguais
        if cpf == cpf[0] * 11:
            return False
            
        # Calcula primeiro dígito verificador
        soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
        resto = soma % 11
        digito1 = 0 if resto < 2 else 11 - resto
        
        # Calcula segundo dígito verificador
        soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
        resto = soma % 11
        digito2 = 0 if resto < 2 else 11 - resto
        
        # Verifica se os dígitos calculados conferem
        return cpf[-2:] == f"{digito1}{digito2}"
    
    @staticmethod
    def validate_password(password):
        """Valida se a senha atende aos critérios mínimos"""
        if len(password) < 6:
            return False, "A senha deve ter pelo menos 6 caracteres"
        if not re.search(r'[A-Za-z]', password):
            return False, "A senha deve conter pelo menos uma letra"
        if not re.search(r'[0-9]', password):
            return False, "A senha deve conter pelo menos um número"
        return True, "Senha válida"
    
    @staticmethod
    def hash_password(password):
        """Gera hash da senha usando bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    @staticmethod
    def check_password(password, hashed):
        """Verifica se a senha confere com o hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed)
    
    @staticmethod
    def get_by_email(email):
        """Busca usuário pelo email"""
        with get_db() as conn:
            usuario = conn.execute('SELECT * FROM usuarios WHERE email = ? AND ativo = 1', (email,)).fetchone()
        return dict(usuario) if usuario else None
    
    @staticmethod
    def get_by_cpf(cpf):
        """Busca usuário pelo CPF"""
        # Remove formatação do CPF
        cpf = re.sub(r'[^0-9]', '', cpf)
        with get_db() as conn:
            usuario = conn.execute('SELECT * FROM usuarios WHERE cpf = ? AND ativo = 1', (cpf,)).fetchone()
        return dict(usuario) if usuario else None
    
    @staticmethod
    def get_by_id(id):
        """Busca usuário pelo ID"""
        with get_db() as conn:
            usuario = conn.execute('SELECT * FROM usuarios WHERE id = ? AND ativo = 1', (id,)).fetchone()
        return dict(usuario) if usuario else None
    
    @staticmethod
    def create(nome, email, cpf, password):
        """Cria um novo usuário"""
        # Validações
        if not Usuario.validate_email(email):
            raise ValueError("Email inválido")
        
        cpf_clean = re.sub(r'[^0-9]', '', cpf)
        if not Usuario.validate_cpf(cpf_clean):
            raise ValueError("CPF inválido")
        
        is_valid, message = Usuario.validate_password(password)
        if not is_valid:
            raise ValueError(message)
        
        # Verifica se email já existe
        if Usuario.get_by_email(email):
            raise ValueError("Email já cadastrado")
        
        # Verifica se CPF já existe
        if Usuario.get_by_cpf(cpf_clean):
            raise ValueError("CPF já cadastrado")
        
        # Cria o usuário
        user_id = str(uuid.uuid4())
        senha_hash = Usuario.hash_password(password)
        avatar_blob = generate_default_avatar(nome)
        
        with get_db() as conn:
            conn.execute('''
                INSERT INTO usuarios (id, nome, email, cpf, senha_hash, avatar) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, nome, email, cpf_clean, senha_hash, avatar_blob))
            conn.commit()
            return user_id
    
    @staticmethod
    def authenticate(email, password):
        """Autentica usuário com email e senha"""
        usuario = Usuario.get_by_email(email)
        if usuario and Usuario.check_password(password, usuario['senha_hash']):
            return usuario
        return None
    
    @staticmethod
    def reset_password_by_cpf(cpf, new_password):
        """Redefine senha usando CPF"""
        cpf_clean = re.sub(r'[^0-9]', '', cpf)
        
        # Valida nova senha
        is_valid, message = Usuario.validate_password(new_password)
        if not is_valid:
            raise ValueError(message)
        
        # Busca usuário pelo CPF
        usuario = Usuario.get_by_cpf(cpf_clean)
        if not usuario:
            raise ValueError("CPF não encontrado")
        
        # Atualiza senha
        senha_hash = Usuario.hash_password(new_password)
        with get_db() as conn:
            conn.execute('''
                UPDATE usuarios 
                SET senha_hash = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE cpf = ?
            ''', (senha_hash, cpf_clean))
            conn.commit()
        
        return True
    
    @staticmethod
    def update_profile(user_id, nome, email):
        """Atualiza perfil do usuário"""
        if not Usuario.validate_email(email):
            raise ValueError("Email inválido")
        
        # Verifica se email já existe para outro usuário
        existing_user = Usuario.get_by_email(email)
        if existing_user and existing_user['id'] != user_id:
            raise ValueError("Email já cadastrado por outro usuário")
        
        with get_db() as conn:
            conn.execute('''
                UPDATE usuarios 
                SET nome = ?, email = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (nome, email, user_id))
            conn.commit()
        
        return True
    
    @staticmethod
    def change_password(user_id, current_password, new_password):
        """Altera senha do usuário"""
        usuario = Usuario.get_by_id(user_id)
        if not usuario:
            raise ValueError("Usuário não encontrado")
        
        # Verifica senha atual
        if not Usuario.check_password(current_password, usuario['senha_hash']):
            raise ValueError("Senha atual incorreta")
        
        # Valida nova senha
        is_valid, message = Usuario.validate_password(new_password)
        if not is_valid:
            raise ValueError(message)
        
        # Atualiza senha
        senha_hash = Usuario.hash_password(new_password)
        with get_db() as conn:
            conn.execute('''
                UPDATE usuarios 
                SET senha_hash = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (senha_hash, user_id))
            conn.commit()
        
        return True
    
    @staticmethod
    def get_avatar_base64(user_id):
        """Retorna avatar do usuário em base64"""
        with get_db() as conn:
            result = conn.execute('SELECT avatar FROM usuarios WHERE id = ?', (user_id,)).fetchone()
            if result and result['avatar']:
                return base64.b64encode(result['avatar']).decode('utf-8')
        return None
    
    @staticmethod
    def update_avatar(user_id, avatar_blob):
        """Atualiza avatar do usuário"""
        with get_db() as conn:
            conn.execute('''
                UPDATE usuarios 
                SET avatar = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (avatar_blob, user_id))
            conn.commit()
        return True