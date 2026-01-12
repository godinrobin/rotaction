#!/bin/bash

# Script de Instalação - WhatsApp Rotation Automation RPA
# Este script configura tudo no seu VPS

set -e

echo "=================================================="
echo "WhatsApp Rotation Automation - Script de Instalação"
echo "=================================================="
echo ""

# Verificar se está rodando como root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ Este script deve ser executado como root (use: sudo bash install.sh)"
    exit 1
fi

# Diretório de instalação
INSTALL_DIR="/opt/whatsapp-rotation"
echo "📁 Diretório de instalação: $INSTALL_DIR"

# 1. Atualizar sistema
echo ""
echo "🔄 Atualizando sistema..."
apt-get update
apt-get upgrade -y

# 2. Instalar dependências do sistema
echo ""
echo "📦 Instalando dependências do sistema..."
apt-get install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    wget \
    curl \
    git \
    chromium-browser \
    chromium-chromedriver \
    supervisor \
    nginx

# 3. Criar diretório de instalação
echo ""
echo "📂 Criando diretório de instalação..."
mkdir -p $INSTALL_DIR
cd $INSTALL_DIR

# 4. Copiar arquivos
echo ""
echo "📋 Copiando arquivos..."
# Assumindo que os arquivos estão no diretório atual
cp /home/ubuntu/whatsapp_rotation_automation.py $INSTALL_DIR/
cp /home/ubuntu/requirements.txt $INSTALL_DIR/
cp /home/ubuntu/.env.example $INSTALL_DIR/.env

# 5. Criar ambiente virtual
echo ""
echo "🐍 Criando ambiente virtual Python..."
python3.11 -m venv $INSTALL_DIR/venv
source $INSTALL_DIR/venv/bin/activate

# 6. Instalar dependências Python
echo ""
echo "📚 Instalando dependências Python..."
pip install --upgrade pip setuptools wheel
pip install -r $INSTALL_DIR/requirements.txt

# 7. Criar diretórios de logs
echo ""
echo "📝 Criando diretórios de logs..."
mkdir -p /var/log/whatsapp-rotation
touch /var/log/whatsapp_rotation.log
touch /var/log/whatsapp_rotation_access.log
touch /var/log/whatsapp_rotation_error.log
chown -R www-data:www-data /var/log/whatsapp-rotation

# 8. Configurar permissões
echo ""
echo "🔐 Configurando permissões..."
chown -R www-data:www-data $INSTALL_DIR
chmod +x $INSTALL_DIR/whatsapp_rotation_automation.py

# 9. Configurar systemd service
echo ""
echo "⚙️ Configurando systemd service..."
cp /home/ubuntu/whatsapp-rotation.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable whatsapp-rotation.service

# 10. Configurar Nginx como reverse proxy
echo ""
echo "🌐 Configurando Nginx..."
cat > /etc/nginx/sites-available/whatsapp-rotation << 'EOF'
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    location /webhook/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
}
EOF

# Habilitar site
ln -sf /etc/nginx/sites-available/whatsapp-rotation /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Testar configuração Nginx
nginx -t

# Reiniciar Nginx
systemctl restart nginx

# 11. Editar arquivo .env
echo ""
echo "⚙️ Configurando variáveis de ambiente..."
echo "Por favor, edite o arquivo .env com suas credenciais:"
echo "nano $INSTALL_DIR/.env"
echo ""

# 12. Iniciar serviço
echo ""
echo "🚀 Iniciando serviço..."
systemctl start whatsapp-rotation.service

# 13. Verificar status
echo ""
echo "📊 Verificando status do serviço..."
systemctl status whatsapp-rotation.service

# 14. Resumo
echo ""
echo "=================================================="
echo "✅ INSTALAÇÃO CONCLUÍDA COM SUCESSO!"
echo "=================================================="
echo ""
echo "📋 Próximos passos:"
echo ""
echo "1. Editar arquivo de configuração:"
echo "   sudo nano $INSTALL_DIR/.env"
echo ""
echo "2. Adicionar suas credenciais:"
echo "   - FACEBOOK_EMAIL"
echo "   - FACEBOOK_PASSWORD"
echo "   - FACEBOOK_PAGE_ID"
echo "   - UAZAPI_URL"
echo "   - UAZAPI_TOKEN"
echo ""
echo "3. Reiniciar o serviço:"
echo "   sudo systemctl restart whatsapp-rotation.service"
echo ""
echo "4. Verificar logs:"
echo "   sudo tail -f /var/log/whatsapp_rotation.log"
echo ""
echo "5. Configurar webhook no Lovable para:"
echo "   https://seu-dominio.com/webhook/whatsapp-rotation"
echo ""
echo "6. Verificar saúde da aplicação:"
echo "   curl http://localhost/health"
echo ""
echo "=================================================="
