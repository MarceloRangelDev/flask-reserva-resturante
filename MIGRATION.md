# Migração para UUIDs e Avatares

## ⚠️ IMPORTANTE - LEIA ANTES DE EXECUTAR

Esta atualização converte o sistema de IDs sequenciais para UUIDs e adiciona suporte a avatares. **É necessário executar uma migração do banco de dados**.

## 🔄 Como Migrar

### 1. Pare o servidor
Se o sistema estiver rodando, pare-o com `Ctrl+C`

### 2. Instale as novas dependências
```bash
pip install -r requirements.txt
```

### 3. Execute a migração
```bash
python migrate_to_uuid.py
```

### 4. Inicie o sistema normalmente
```bash
python app.py
```

## ✨ Novas Funcionalidades

### Avatares Automáticos
- **Usuários**: Avatar gerado automaticamente com iniciais do nome
- **Restaurantes**: Avatar gerado automaticamente com iniciais do nome
- **Formato**: Imagens PNG armazenadas como BLOB no banco
- **Fallback**: Se não houver avatar, mostra iniciais em círculo colorido

### UUIDs
- **Todos os registros** agora usam UUIDs em vez de IDs sequenciais
- **Maior segurança**: IDs não são previsíveis
- **Compatibilidade**: APIs externas podem usar UUIDs únicos

## 🔧 URLs de Avatar

### Usuários
```
GET /avatar/user/<user_id>
```

### Restaurantes  
```
GET /avatar/restaurant/<restaurant_id>
```

## 📝 Uso nos Templates

```html
<!-- Avatar do usuário -->
<img src="{{ avatar_url('user', user.id) }}" alt="{{ user.nome }}" class="w-10 h-10 rounded-full">

<!-- Avatar do restaurante -->
<img src="{{ avatar_url('restaurant', restaurante.id) }}" alt="{{ restaurante.nome }}" class="w-10 h-10 rounded-full">

<!-- Ou use o helper completo com fallback -->
{{ avatar_img_tag('user', user.id, user.nome, 'w-12 h-12 rounded-full') | safe }}
```

## 🛡️ Backup Automático

O script de migração cria automaticamente um backup do banco atual como `restaurant_reservations.db.backup` antes de fazer qualquer alteração.

## ⚡ Performance

- Avatares são servidos diretamente do banco
- Cache automático pelo navegador
- Imagens otimizadas em PNG
- Fallback rápido para iniciais

## 🔍 Verificação

Após a migração, verifique se:
- [ ] Login funciona normalmente
- [ ] Avatares aparecem nos perfis
- [ ] Todas as funcionalidades continuam funcionando
- [ ] IDs são strings UUID em vez de números

## 🆘 Problemas?

Se algo der errado:
1. Pare o servidor
2. Restaure o backup: `copy restaurant_reservations.db.backup restaurant_reservations.db`
3. Execute o sistema com a versão anterior
4. Reporte o problema