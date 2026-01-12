# 📱 Guia Completo - WhatsApp Rotation Automation RPA

## 📋 Índice
1. [Visão Geral](#visão-geral)
2. [Pré-requisitos](#pré-requisitos)
3. [Instalação Passo a Passo](#instalação-passo-a-passo)
4. [Configuração](#configuração)
5. [Teste](#teste)
6. [Troubleshooting](#troubleshooting)
7. [Monitoramento](#monitoramento)

---

## 🎯 Visão Geral

Este sistema automatiza completamente a troca de números de WhatsApp na sua página do Facebook quando você atinge 30 leads. O fluxo é:

```
Lovable Bot (30 leads) 
    ↓
Webhook para seu servidor
    ↓
Script Python (RPA)
    ↓
Login no Facebook
    ↓
Conectar novo número
    ↓
Capturar código via Uazapi
    ↓
Inserir código no Facebook
    ↓
Remover número antigo
    ↓
✅ Pronto para novos leads!
```

---

## ✅ Pré-requisitos

Antes de começar, você precisa ter:

1. **VPS da Hostinger** com Easy Panel instalado
2. **Acesso SSH** ao seu VPS
3. **Credenciais do Facebook:**
   - Email
   - Senha
   - ID da página (encontre em: facebook.com/pages/{PAGE_ID})

4. **Credenciais da Uazapi:**
   - URL do servidor (ex: https://realbot.uazapi.com)
   - Admin Token (chave de API)

5. **Seu bot no Lovable** configurado para enviar webhook

---

## 🚀 Instalação Passo a Passo

### Passo 1: Acessar o VPS via SSH

```bash
ssh root@seu-ip-vps
# ou
ssh usuario@seu-ip-vps
```

### Passo 2: Baixar e Executar Script de Instalação

```bash
# Fazer download do script
wget https://seu-dominio.com/install.sh

# Ou copiar o arquivo manualmente para o VPS
scp install.sh root@seu-ip-vps:/root/

# Executar o script
sudo bash install.sh
```

**O script vai:**
- ✅ Atualizar o sistema
- ✅ Instalar Python 3.11 e dependências
- ✅ Instalar Chrome e Chromedriver
- ✅ Criar ambiente virtual Python
- ✅ Instalar dependências Python
- ✅ Configurar Nginx como reverse proxy
- ✅ Configurar systemd service
- ✅ Iniciar o serviço automaticamente

### Passo 3: Configurar Variáveis de Ambiente

Após a instalação, edite o arquivo `.env`:

```bash
sudo nano /opt/whatsapp-rotation/.env
```

Preencha com suas credenciais:

```env
# Configurações do Facebook
FACEBOOK_EMAIL=seu-email@gmail.com
FACEBOOK_PASSWORD=sua-senha-facebook
FACEBOOK_PAGE_ID=61579099648490

# Configurações da Uazapi
UAZAPI_URL=https://realbot.uazapi.com
UAZAPI_TOKEN=seu-token-aqui

# Configurações da Aplicação
FLASK_ENV=production
FLASK_DEBUG=False
```

**Salve:** `Ctrl + O` → `Enter` → `Ctrl + X`

### Passo 4: Reiniciar o Serviço

```bash
sudo systemctl restart whatsapp-rotation.service
```

### Passo 5: Verificar Status

```bash
sudo systemctl status whatsapp-rotation.service
```

Você deve ver: `Active: active (running)`

---

## ⚙️ Configuração

### Configurar Webhook no Lovable

No seu bot do Lovable, configure o webhook para chamar:

```
https://seu-dominio.com/webhook/whatsapp-rotation
```

**Método:** POST

**Payload esperado:**
```json
{
  "event": "instance_rotation",
  "reason": "limit_reached",
  "old_instance": {
    "id": "3a0de26e-...",
    "name": "WhatsApp 01 - TIM",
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
}
```

### Configurar DNS (Opcional)

Se você quer usar um domínio em vez de IP:

1. Acesse seu painel de DNS
2. Crie um registro A apontando para o IP do seu VPS
3. Configure SSL/HTTPS (recomendado)

---

## 🧪 Teste

### Teste 1: Verificar Saúde da Aplicação

```bash
curl http://localhost/health
```

Resposta esperada:
```json
{
  "status": "healthy",
  "timestamp": "2026-01-12T15:30:00",
  "service": "WhatsApp Rotation Automation"
}
```

### Teste 2: Simular Webhook

```bash
curl -X POST http://localhost/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "reason": "limit_reached",
    "old_instance": {
      "phone": "5527981087007"
    },
    "new_instance": {
      "phone": "5527999999999"
    }
  }'
```

Resposta esperada:
```json
{
  "status": "processing",
  "message": "Rotação iniciada",
  "new_number": "5527999999999",
  "old_number": "5527981087007"
}
```

### Teste 3: Verificar Logs

```bash
# Logs da aplicação
sudo tail -f /var/log/whatsapp_rotation.log

# Logs de acesso
sudo tail -f /var/log/whatsapp_rotation_access.log

# Logs de erro
sudo tail -f /var/log/whatsapp_rotation_error.log
```

---

## 🔧 Troubleshooting

### ❌ Serviço não inicia

```bash
# Verificar status
sudo systemctl status whatsapp-rotation.service

# Ver logs detalhados
sudo journalctl -u whatsapp-rotation.service -n 50

# Reiniciar
sudo systemctl restart whatsapp-rotation.service
```

### ❌ Erro de login no Facebook

- Verifique se a senha está correta
- Verifique se há verificação em 2 fatores ativada (desative temporariamente)
- Verifique se a conta não está bloqueada

### ❌ Código não é capturado

- Verifique se o token da Uazapi está correto
- Verifique se o número está conectado na Uazapi
- Verifique se a mensagem de código chega no WhatsApp

### ❌ Nginx retorna erro 502

```bash
# Verificar se a aplicação está rodando
curl http://localhost:5000/health

# Se não responder, reiniciar
sudo systemctl restart whatsapp-rotation.service
```

### ❌ Permissão negada

```bash
# Corrigir permissões
sudo chown -R www-data:www-data /opt/whatsapp-rotation
sudo chmod -R 755 /opt/whatsapp-rotation
```

---

## 📊 Monitoramento

### Ver Status em Tempo Real

```bash
# Monitorar logs ao vivo
sudo tail -f /var/log/whatsapp_rotation.log

# Ou usar journalctl
sudo journalctl -u whatsapp-rotation.service -f
```

### Verificar Uso de Recursos

```bash
# CPU e Memória
top -p $(pgrep -f gunicorn)

# Espaço em disco
df -h

# Conexões ativas
netstat -an | grep :5000
```

### Reiniciar Serviço (se necessário)

```bash
sudo systemctl restart whatsapp-rotation.service
```

### Parar Serviço

```bash
sudo systemctl stop whatsapp-rotation.service
```

### Iniciar Serviço

```bash
sudo systemctl start whatsapp-rotation.service
```

---

## 📝 Logs Importantes

Os logs são salvos em:
- `/var/log/whatsapp_rotation.log` - Logs da aplicação
- `/var/log/whatsapp_rotation_access.log` - Logs de acesso HTTP
- `/var/log/whatsapp_rotation_error.log` - Logs de erro

### Exemplo de Log Bem-Sucedido

```
2026-01-12 15:30:00 - whatsapp_rotation_automation - INFO - ============================================================
2026-01-12 15:30:00 - whatsapp_rotation_automation - INFO - 🔄 INICIANDO ROTAÇÃO DE NÚMEROS
2026-01-12 15:30:00 - whatsapp_rotation_automation - INFO - Número novo: 5527999999999
2026-01-12 15:30:00 - whatsapp_rotation_automation - INFO - Número antigo: 5527981087007
2026-01-12 15:30:00 - whatsapp_rotation_automation - INFO - ============================================================
2026-01-12 15:30:01 - whatsapp_rotation_automation - INFO - ✅ WebDriver configurado com sucesso
2026-01-12 15:30:05 - whatsapp_rotation_automation - INFO - ✅ Login realizado com sucesso
2026-01-12 15:30:07 - whatsapp_rotation_automation - INFO - 🔧 Navegando para configurações de WhatsApp...
2026-01-12 15:30:10 - whatsapp_rotation_automation - INFO - 📱 Conectando novo número: 5527999999999
2026-01-12 15:30:12 - whatsapp_rotation_automation - INFO - ✅ Número inserido: 5527999999999
2026-01-12 15:30:13 - whatsapp_rotation_automation - INFO - 📤 Código de verificação solicitado
2026-01-12 15:30:15 - whatsapp_rotation_automation - INFO - 🔍 Buscando código de verificação para 5527999999999...
2026-01-12 15:30:20 - whatsapp_rotation_automation - INFO - ✅ Código encontrado: 123456
2026-01-12 15:30:22 - whatsapp_rotation_automation - INFO - 🔐 Inserindo código de verificação: 123456
2026-01-12 15:30:24 - whatsapp_rotation_automation - INFO - ✅ Código confirmado
2026-01-12 15:30:26 - whatsapp_rotation_automation - INFO - 🗑️ Removendo número antigo: 5527981087007
2026-01-12 15:30:28 - whatsapp_rotation_automation - INFO - ✅ Número removido com sucesso
2026-01-12 15:30:28 - whatsapp_rotation_automation - INFO - ============================================================
2026-01-12 15:30:28 - whatsapp_rotation_automation - INFO - ✅ ROTAÇÃO CONCLUÍDA COM SUCESSO!
2026-01-12 15:30:28 - whatsapp_rotation_automation - INFO - ============================================================
```

---

## 🎉 Pronto!

Seu sistema está configurado e pronto para funcionar! 

**Quando você atingir 30 leads no seu bot Lovable:**
1. ✅ Webhook é enviado automaticamente
2. ✅ Script conecta o novo número no Facebook
3. ✅ Código é capturado automaticamente via Uazapi
4. ✅ Número antigo é removido
5. ✅ Sistema fica pronto para novos leads

---

## 📞 Suporte

Se tiver problemas:

1. Verifique os logs: `sudo tail -f /var/log/whatsapp_rotation.log`
2. Teste o webhook manualmente
3. Verifique credenciais do Facebook e Uazapi
4. Reinicie o serviço: `sudo systemctl restart whatsapp-rotation.service`

---

**Desenvolvido com ❤️ para automatizar seu negócio**
