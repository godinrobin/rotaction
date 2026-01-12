# 🔐 Atualização v2.0 - 2FA Interno com PyOTP

## 📝 O que mudou?

A versão 2.0 agora **gera o código 2FA internamente** usando a biblioteca `pyotp`, em vez de consultar um site externo.

### ✨ Benefícios:

- ✅ **Mais rápido:** Não precisa consultar site externo
- ✅ **Mais seguro:** Chave secreta fica no seu servidor
- ✅ **Mais confiável:** Não depende de terceiros
- ✅ **100% Autônomo:** Funciona completamente offline
- ✅ **Sem delays:** Código gerado instantaneamente

---

## 🔧 Como Atualizar

### Passo 1: Parar o Serviço

```bash
sudo systemctl stop whatsapp-rotation.service
```

### Passo 2: Fazer Backup

```bash
sudo bash /opt/whatsapp-rotation/backup_restore.sh backup
```

### Passo 3: Copiar Novo Script

```bash
# Copie o arquivo whatsapp_rotation_automation.py para:
sudo cp whatsapp_rotation_automation.py /opt/whatsapp-rotation/
```

### Passo 4: Instalar Dependência

```bash
cd /opt/whatsapp-rotation
source venv/bin/activate
pip install pyotp==2.9.0
```

### Passo 5: Atualizar .env

```bash
sudo nano /opt/whatsapp-rotation/.env
```

Adicione a chave secreta:

```env
FACEBOOK_2FA_SECRET=HHG5ILRZ7RO5XMOZAMZAS5QAD6VN4NRX
```

### Passo 6: Reiniciar Serviço

```bash
sudo systemctl start whatsapp-rotation.service
```

### Passo 7: Verificar Status

```bash
sudo systemctl status whatsapp-rotation.service
sudo tail -f /var/log/whatsapp_rotation.log
```

---

## 📊 Comparação: Antes vs Depois

| Aspecto | v1.0 (2fa.live) | v2.0 (PyOTP) |
|---------|-----------------|--------------|
| **Método** | Consulta site externo | Gera internamente |
| **Velocidade** | ~5-10 segundos | Instantâneo |
| **Dependência** | 2fa.live online | Nenhuma |
| **Segurança** | Chave em site externo | Chave no servidor |
| **Confiabilidade** | Depende de terceiros | 100% confiável |
| **Configuração** | Sem chave secreta | Requer chave secreta |

---

## 🔑 Onde Encontrar Sua Chave Secreta 2FA

Se você não tem a chave secreta, pode recuperá-la:

### No Google Authenticator:
1. Abra Google Authenticator
2. Toque no ícone de engrenagem (Configurações)
3. Selecione a conta do Facebook
4. Toque em "Chave de configuração"
5. Copie a chave (formato: XXXX XXXX XXXX...)

### No Microsoft Authenticator:
1. Abra Microsoft Authenticator
2. Toque na conta do Facebook
3. Toque em "Mostrar código"
4. Procure pela chave secreta

### No Authy:
1. Abra Authy
2. Toque na conta do Facebook
3. Toque em "Menu" (três pontos)
4. Selecione "Show Backup Codes"
5. A chave estará lá

---

## ✅ Verificar se Está Funcionando

### Teste 1: Verificar Chave no .env

```bash
grep FACEBOOK_2FA_SECRET /opt/whatsapp-rotation/.env
```

Deve retornar algo como:
```
FACEBOOK_2FA_SECRET=HHG5ILRZ7RO5XMOZAMZAS5QAD6VN4NRX
```

### Teste 2: Verificar Logs

```bash
sudo tail -f /var/log/whatsapp_rotation.log | grep "2FA"
```

Deve mostrar:
```
🔐 Gerando código 2FA internamente...
✅ Código 2FA gerado: 123456
```

### Teste 3: Simular Rotação

```bash
curl -X POST http://localhost/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "old_instance": {"phone": "5527981087007"},
    "new_instance": {"phone": "5527999999999"}
  }'
```

Verifique os logs para confirmar que o código foi gerado.

---

## 🐛 Troubleshooting

### ❌ Erro: "Chave secreta 2FA não configurada"

**Solução:** Adicione a chave no `.env`:
```bash
sudo nano /opt/whatsapp-rotation/.env
# Adicione: FACEBOOK_2FA_SECRET=sua-chave-aqui
```

### ❌ Erro: "Falha ao gerar código 2FA"

**Solução:** Verifique se a chave está no formato correto:
- Deve ter 32 caracteres
- Sem espaços
- Apenas letras maiúsculas e números

### ❌ Erro: "ModuleNotFoundError: No module named 'pyotp'"

**Solução:** Instale a dependência:
```bash
cd /opt/whatsapp-rotation
source venv/bin/activate
pip install pyotp==2.9.0
```

### ❌ Código gerado está incorreto

**Solução:** Verifique se a chave secreta está correta. O código muda a cada 30 segundos.

---

## 📚 Como Funciona PyOTP

A biblioteca `pyotp` implementa o padrão **TOTP** (Time-based One-Time Password):

1. **Chave Secreta:** Você fornece a chave (32 caracteres)
2. **Timestamp:** Sistema usa o horário atual
3. **Geração:** Combina chave + timestamp para gerar código
4. **Validade:** Código é válido por 30 segundos
5. **Sincronização:** Funciona em qualquer dispositivo com hora sincronizada

Isso é o mesmo algoritmo usado por:
- Google Authenticator
- Microsoft Authenticator
- Authy
- Facebook 2FA

---

## 🔒 Segurança

### ✅ Seguro Porque:
- Chave fica apenas no seu servidor
- Código gerado localmente (sem requisições externas)
- Algoritmo TOTP é padrão de indústria
- Sem armazenamento de senhas

### ⚠️ Cuidados:
- **Não compartilhe a chave secreta**
- **Faça backup da chave** (em local seguro)
- **Use HTTPS** para o webhook
- **Mantenha o servidor seguro**

---

## 📞 Suporte

Se tiver problemas:

1. Verifique os logs: `sudo tail -f /var/log/whatsapp_rotation.log`
2. Confirme a chave secreta está correta
3. Teste manualmente com `test_configuration.py`
4. Consulte o FAQ.md

---

## 🎉 Pronto!

Sua automação agora está 100% independente e segura com 2FA interno!

**Desenvolvido com ❤️ para máxima segurança e confiabilidade**
