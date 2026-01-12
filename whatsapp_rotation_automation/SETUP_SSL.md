# 🔒 Configuração SSL/HTTPS - WhatsApp Rotation Automation

## 📋 Por que SSL/HTTPS?

- ✅ **Segurança:** Protege dados sensíveis em trânsito
- ✅ **Confiança:** Webhooks do Lovable exigem HTTPS
- ✅ **Profissionalismo:** Essencial para produção
- ✅ **Grátis:** Let's Encrypt oferece certificados gratuitos

---

## 🚀 Instalação Rápida com Let's Encrypt

### Passo 1: Instalar Certbot

```bash
sudo apt-get update
sudo apt-get install -y certbot python3-certbot-nginx
```

### Passo 2: Gerar Certificado

```bash
# Substitua seu-dominio.com pelo seu domínio real
sudo certbot certonly --nginx -d seu-dominio.com

# Ou sem validação prévia (mais rápido)
sudo certbot certonly --standalone -d seu-dominio.com
```

### Passo 3: Atualizar Configuração Nginx

```bash
# Editar arquivo de configuração
sudo nano /etc/nginx/sites-available/whatsapp-rotation
```

Descomente e atualize as linhas SSL:

```nginx
ssl_certificate /etc/letsencrypt/live/seu-dominio.com/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/seu-dominio.com/privkey.pem;
```

### Passo 4: Testar e Aplicar

```bash
# Testar sintaxe
sudo nginx -t

# Recarregar Nginx
sudo systemctl reload nginx
```

### Passo 5: Renovação Automática

```bash
# Verificar se renovação automática está ativa
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer

# Testar renovação
sudo certbot renew --dry-run
```

---

## 🔐 Configuração Manual com Certificado Auto-Assinado

Se não quiser usar Let's Encrypt:

### Passo 1: Gerar Certificado Auto-Assinado

```bash
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/whatsapp-rotation.key \
  -out /etc/ssl/certs/whatsapp-rotation.crt

# Responder às perguntas (pode deixar em branco)
```

### Passo 2: Atualizar Nginx

```nginx
ssl_certificate /etc/ssl/certs/whatsapp-rotation.crt;
ssl_certificate_key /etc/ssl/private/whatsapp-rotation.key;
```

### Passo 3: Recarregar Nginx

```bash
sudo systemctl reload nginx
```

**Nota:** Certificados auto-assinados geram avisos no navegador, mas funcionam para webhooks.

---

## 🧪 Testar SSL

### Teste 1: Verificar Certificado

```bash
# Verificar certificado
openssl x509 -in /etc/letsencrypt/live/seu-dominio.com/fullchain.pem -text -noout

# Ou para auto-assinado
openssl x509 -in /etc/ssl/certs/whatsapp-rotation.crt -text -noout
```

### Teste 2: Verificar HTTPS

```bash
# Testar HTTPS
curl -I https://seu-dominio.com/health

# Deve retornar 200 OK
```

### Teste 3: Verificar Webhook

```bash
curl -X POST https://seu-dominio.com/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "old_instance": {"phone": "5527981087007"},
    "new_instance": {"phone": "5527999999999"}
  }'
```

### Teste 4: Validar SSL Online

Acesse: https://www.ssllabs.com/ssltest/

Insira seu domínio e verifique a classificação.

---

## 🔧 Troubleshooting SSL

### ❌ Erro: "Connection refused"

```bash
# Verificar se Nginx está rodando
sudo systemctl status nginx

# Reiniciar Nginx
sudo systemctl restart nginx
```

### ❌ Erro: "Certificate not found"

```bash
# Verificar caminho do certificado
ls -la /etc/letsencrypt/live/seu-dominio.com/

# Se não existir, gerar novo
sudo certbot certonly --nginx -d seu-dominio.com
```

### ❌ Erro: "Mixed content"

Se receber aviso de conteúdo misto:

```nginx
# Adicionar header no Nginx
add_header Content-Security-Policy "upgrade-insecure-requests" always;
```

### ❌ Erro: "Certificate expired"

```bash
# Renovar manualmente
sudo certbot renew --force-renewal

# Recarregar Nginx
sudo systemctl reload nginx
```

---

## 📊 Monitoramento SSL

### Verificar Data de Expiração

```bash
# Let's Encrypt
sudo certbot certificates

# Auto-assinado
openssl x509 -in /etc/ssl/certs/whatsapp-rotation.crt -noout -dates
```

### Configurar Alerta de Expiração

```bash
# Adicionar ao crontab
sudo crontab -e

# Adicionar linha (verifica todo dia às 9h)
0 9 * * * certbot renew --quiet && systemctl reload nginx
```

---

## 🎯 Checklist Final

- ✅ Certificado SSL instalado
- ✅ Nginx configurado com SSL
- ✅ HTTPS funcionando
- ✅ Webhook respondendo em HTTPS
- ✅ Redirecionamento HTTP → HTTPS ativo
- ✅ Headers de segurança configurados
- ✅ Renovação automática ativa

---

## 📝 Configuração Completa de Exemplo

```nginx
server {
    listen 443 ssl http2;
    server_name seu-dominio.com;
    
    ssl_certificate /etc/letsencrypt/live/seu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/seu-dominio.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    location /webhook/whatsapp-rotation {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
    }
}

server {
    listen 80;
    server_name seu-dominio.com;
    return 301 https://$server_name$request_uri;
}
```

---

**Desenvolvido com ❤️ para segurança máxima**
