# 🧪 Guia de Testes - WhatsApp Rotation Automation

## 📋 Índice de Testes

1. [Teste de Configuração](#teste-de-configuração)
2. [Teste de Conectividade](#teste-de-conectividade)
3. [Teste de Credenciais](#teste-de-credenciais)
4. [Teste de Webhook](#teste-de-webhook)
5. [Teste de Integração Completa](#teste-de-integração-completa)
6. [Teste de Produção](#teste-de-produção)

---

## ✅ Teste de Configuração

### Executar Script de Validação

```bash
cd /opt/whatsapp-rotation
python3 test_configuration.py
```

**Esperado:** Todos os testes passam ✅

**Se falhar:** Corrija os erros listados e tente novamente.

---

## 🌐 Teste de Conectividade

### Teste 1: Verificar Acesso ao Facebook

```bash
curl -I https://www.facebook.com
```

**Esperado:**
```
HTTP/1.1 200 OK
```

### Teste 2: Verificar Acesso à Uazapi

```bash
curl -I https://realbot.uazapi.com
```

**Esperado:**
```
HTTP/1.1 200 OK
```

### Teste 3: Verificar Acesso ao 2fa.live

```bash
curl -I https://2fa.live
```

**Esperado:**
```
HTTP/1.1 200 OK
```

---

## 🔐 Teste de Credenciais

### Teste 1: Validar Token Uazapi

```bash
curl -X GET https://realbot.uazapi.com/instance/list \
  -H "token: OCkCnqsZadJhdyPfciUFFabYiihcEDtBSYjtuNGPh2j2987VSY" \
  -H "Content-Type: application/json"
```

**Esperado:**
```json
{
  "success": true,
  "data": [
    {
      "id": "...",
      "name": "...",
      "phone": "...",
      "status": "connected"
    }
  ]
}
```

**Se falhar:** Token está errado ou expirado.

### Teste 2: Validar Credenciais Facebook

Acesse manualmente: https://www.facebook.com/login

- ✅ Email está correto?
- ✅ Senha está correta?
- ✅ Conta não está bloqueada?
- ✅ 2FA está funcionando?

---

## 📨 Teste de Webhook

### Teste 1: Verificar Saúde da Aplicação

```bash
curl http://localhost/health
```

**Esperado:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-12T15:30:00",
  "service": "WhatsApp Rotation Automation"
}
```

### Teste 2: Testar Webhook Localmente

```bash
curl -X POST http://localhost/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "reason": "limit_reached",
    "old_instance": {
      "id": "3a0de26e-...",
      "name": "WhatsApp 01",
      "phone": "5527981087007",
      "active_flows": 30
    },
    "new_instance": {
      "id": "a84b2ce4-...",
      "name": "Wpp 02",
      "phone": "5527999999999",
      "active_flows": 0
    },
    "timestamp": "2026-01-12T15:30:00Z"
  }'
```

**Esperado:**
```json
{
  "status": "processing",
  "message": "Rotação iniciada",
  "new_number": "5527999999999",
  "old_number": "5527981087007"
}
```

### Teste 3: Testar Webhook via Nginx

```bash
curl -X POST http://seu-dominio.com/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "old_instance": {"phone": "5527981087007"},
    "new_instance": {"phone": "5527999999999"}
  }'
```

**Esperado:** Mesma resposta do Teste 2

### Teste 4: Testar com HTTPS

```bash
curl -X POST https://seu-dominio.com/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "old_instance": {"phone": "5527981087007"},
    "new_instance": {"phone": "5527999999999"}
  }'
```

**Esperado:** Mesma resposta

---

## 🔄 Teste de Integração Completa

### Teste 1: Simular Rotação Completa

**Pré-requisitos:**
- ✅ Facebook logado manualmente (para verificar)
- ✅ Números prontos para testar
- ✅ 2fa.live acessível
- ✅ Uazapi com números conectados

**Procedimento:**

1. Abra os logs:
```bash
sudo tail -f /var/log/whatsapp_rotation.log
```

2. Em outro terminal, envie o webhook:
```bash
curl -X POST http://localhost/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "old_instance": {"phone": "5527981087007"},
    "new_instance": {"phone": "5527999999999"}
  }'
```

3. Monitore os logs e verifique cada etapa:
```
✅ WebDriver configurado
✅ Login realizado
✅ Navegando para configurações
✅ Conectando novo número
✅ Código solicitado
✅ Código encontrado
✅ Código inserido
✅ Número removido
✅ ROTAÇÃO CONCLUÍDA COM SUCESSO!
```

### Teste 2: Verificar Resultado no Facebook

Após a rotação:

1. Acesse: https://business.facebook.com/pages/{PAGE_ID}/settings
2. Verifique:
   - ✅ Novo número está conectado?
   - ✅ Novo número está marcado como principal?
   - ✅ Número antigo foi removido?

---

## 🚀 Teste de Produção

### Teste 1: Configurar Webhook no Lovable

1. Acesse seu bot no Lovable
2. Configure o webhook para:
   ```
   https://seu-dominio.com/webhook/whatsapp-rotation
   ```
3. Método: POST
4. Salve

### Teste 2: Simular 30 Leads

1. Inicie seu bot no Lovable
2. Simule 30 leads chegando
3. Verifique se o webhook é disparado
4. Monitore os logs da rotação

### Teste 3: Verificar Resultado

Após a rotação:
- ✅ Novo número está conectado no Facebook?
- ✅ Número antigo foi removido?
- ✅ Bot continua funcionando normalmente?

### Teste 4: Teste de Carga

Simule múltiplas rotações:

```bash
# Script para simular 5 rotações
for i in {1..5}; do
  echo "Rotação $i..."
  curl -X POST http://localhost/webhook/whatsapp-rotation \
    -H "Content-Type: application/json" \
    -d "{
      \"event\": \"instance_rotation\",
      \"old_instance\": {\"phone\": \"552798108700$i\"},
      \"new_instance\": {\"phone\": \"552799999999$i\"}
    }"
  sleep 5
done
```

**Esperado:** Todas as rotações processadas sem erro.

---

## 📊 Checklist de Testes

### Pré-Instalação
- [ ] VPS está acessível via SSH
- [ ] Python 3.11 está instalado
- [ ] Pip está funcionando

### Pós-Instalação
- [ ] Script foi instalado em `/opt/whatsapp-rotation`
- [ ] Arquivo `.env` foi criado
- [ ] Credenciais foram preenchidas
- [ ] Permissões estão corretas

### Configuração
- [ ] Arquivo `.env` tem todas as variáveis
- [ ] Token Uazapi é válido
- [ ] Credenciais Facebook são válidas
- [ ] Page ID está correto

### Serviço
- [ ] Serviço systemd foi criado
- [ ] Serviço inicia automaticamente
- [ ] Serviço está rodando
- [ ] Logs estão sendo gerados

### Nginx
- [ ] Nginx está rodando
- [ ] Configuração está correta
- [ ] Reverse proxy está funcionando
- [ ] SSL/HTTPS está configurado (opcional)

### Webhook
- [ ] Endpoint `/health` responde
- [ ] Endpoint `/` responde
- [ ] Endpoint `/webhook/whatsapp-rotation` responde
- [ ] Webhook aceita POST com JSON válido

### Integração
- [ ] Facebook login funciona
- [ ] 2FA é capturado automaticamente
- [ ] Código de verificação é capturado
- [ ] Número é conectado com sucesso
- [ ] Número antigo é removido

### Produção
- [ ] Webhook no Lovable está configurado
- [ ] Rotação funciona quando 30 leads são atingidos
- [ ] Logs mostram sucesso
- [ ] Facebook mostra novo número conectado

---

## 🔍 Debugging

### Ativar Modo Debug

```bash
# Editar arquivo .env
sudo nano /opt/whatsapp-rotation/.env

# Adicionar ou mudar
FLASK_DEBUG=True
```

### Ver Logs Detalhados

```bash
# Logs da aplicação
sudo tail -f /var/log/whatsapp_rotation.log

# Logs de acesso Nginx
sudo tail -f /var/log/nginx/whatsapp_rotation_access.log

# Logs de erro Nginx
sudo tail -f /var/log/nginx/whatsapp_rotation_error.log

# Logs do systemd
sudo journalctl -u whatsapp-rotation.service -f
```

### Capturar Screenshot do Browser

O script salva screenshots automaticamente em caso de erro. Verifique em:
```bash
ls -la /opt/whatsapp-rotation/screenshots/
```

---

## ✅ Teste Final

Se todos os testes passarem:

```bash
echo "✅ Sistema pronto para produção!"
```

Você pode:
- ✅ Configurar webhook no Lovable
- ✅ Deixar rodando 24/7
- ✅ Monitorar via logs
- ✅ Fazer backups regularmente

---

**Desenvolvido com ❤️ para garantir qualidade**
