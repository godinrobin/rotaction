# 🤖 WhatsApp Rotation Automation RPA

Um sistema de automação RPA (Robotic Process Automation) que troca automaticamente números de WhatsApp na sua página do Facebook quando você atinge 30 leads.

## ✨ Funcionalidades

- 🔄 **Rotação Automática:** Troca números quando limite de leads é atingido
- 🌐 **Integração Lovable:** Recebe webhooks do seu bot
- 📱 **Captura de Código:** Obtém código de verificação automaticamente via Uazapi
- 🔐 **Login Automático:** Faz login no Facebook automaticamente
- 🗑️ **Limpeza:** Remove número antigo após conectar novo
- 📊 **Logs Detalhados:** Rastreia cada etapa do processo
- 🚀 **24/7:** Roda continuamente no seu VPS

## 🏗️ Arquitetura

```
┌─────────────────────┐
│   Lovable Bot       │
│   (30 leads)        │
└──────────┬──────────┘
           │
           │ Webhook POST
           ▼
┌─────────────────────┐
│  Seu VPS (Hostinger)│
│   - Flask Server    │
│   - Selenium RPA    │
└──────────┬──────────┘
           │
      ┌────┴────┐
      │          │
      ▼          ▼
  ┌────────┐  ┌────────┐
  │Facebook│  │ Uazapi │
  │ (Login)│  │(Código)│
  └────────┘  └────────┘
```

## 📋 Arquivos Inclusos

| Arquivo | Descrição |
|---------|-----------|
| `whatsapp_rotation_automation.py` | Script principal (RPA) |
| `requirements.txt` | Dependências Python |
| `.env.example` | Exemplo de configuração |
| `install.sh` | Script de instalação automática |
| `whatsapp-rotation.service` | Arquivo systemd para auto-inicialização |
| `GUIA_INSTALACAO.md` | Guia passo a passo de instalação |
| `README.md` | Este arquivo |

## 🚀 Quick Start

### 1. Instalação Rápida

```bash
# No seu VPS
sudo bash install.sh
```

### 2. Configurar Credenciais

```bash
sudo nano /opt/whatsapp-rotation/.env
```

### 3. Reiniciar Serviço

```bash
sudo systemctl restart whatsapp-rotation.service
```

### 4. Configurar Webhook no Lovable

```
https://seu-dominio.com/webhook/whatsapp-rotation
```

## 📊 Endpoints

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/` | GET | Informações da API |
| `/health` | GET | Verificação de saúde |
| `/webhook/whatsapp-rotation` | POST | Recebe webhook do Lovable |

## 🔧 Configuração

### Variáveis de Ambiente

```env
# Facebook
FACEBOOK_EMAIL=seu-email@gmail.com
FACEBOOK_PASSWORD=sua-senha
FACEBOOK_PAGE_ID=seu-page-id

# Uazapi
UAZAPI_URL=https://realbot.uazapi.com
UAZAPI_TOKEN=seu-token

# Aplicação
FLASK_ENV=production
FLASK_DEBUG=False
```

## 📝 Fluxo de Execução

```
1. Webhook recebido do Lovable
   ↓
2. Validar dados (números antigo e novo)
   ↓
3. Iniciar Selenium WebDriver
   ↓
4. Login no Facebook
   ↓
5. Navegar para configurações de WhatsApp
   ↓
6. Conectar novo número
   ↓
7. Solicitar código de verificação
   ↓
8. Consultar Uazapi para obter código
   ↓
9. Inserir código no Facebook
   ↓
10. Remover número antigo
    ↓
✅ Rotação concluída com sucesso!
```

## 📊 Monitoramento

### Ver Logs

```bash
# Logs da aplicação
sudo tail -f /var/log/whatsapp_rotation.log

# Logs de acesso
sudo tail -f /var/log/whatsapp_rotation_access.log

# Logs de erro
sudo tail -f /var/log/whatsapp_rotation_error.log
```

### Status do Serviço

```bash
sudo systemctl status whatsapp-rotation.service
```

### Testar Webhook

```bash
curl -X POST http://localhost/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "old_instance": {"phone": "5527981087007"},
    "new_instance": {"phone": "5527999999999"}
  }'
```

## 🔒 Segurança

- ✅ Credenciais em variáveis de ambiente (não no código)
- ✅ HTTPS recomendado para webhook
- ✅ Validação de dados do webhook
- ✅ Logs detalhados para auditoria
- ✅ Timeout de segurança para operações

## 🐛 Troubleshooting

### Serviço não inicia
```bash
sudo journalctl -u whatsapp-rotation.service -n 50
```

### Erro de login
- Verifique credenciais do Facebook
- Desative 2FA temporariamente
- Verifique se conta não está bloqueada

### Código não é capturado
- Verifique token da Uazapi
- Verifique se número está conectado na Uazapi
- Verifique logs

## 📞 Suporte

Para mais informações, consulte o `GUIA_INSTALACAO.md`.

## 📄 Licença

Desenvolvido para uso privado.

---

**Desenvolvido com ❤️ para automatizar seu negócio**
