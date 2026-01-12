#!/bin/bash

# Script de Backup e Restauração
# Faz backup das configurações e logs

INSTALL_DIR="/opt/whatsapp-rotation"
BACKUP_DIR="/opt/whatsapp-rotation/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=================================================="
echo "Backup e Restauração - WhatsApp Rotation"
echo "=================================================="
echo ""

# Verificar se está rodando como root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}❌ Este script deve ser executado como root${NC}"
    exit 1
fi

# Função de backup
backup() {
    echo -e "${YELLOW}📦 Criando backup...${NC}"
    
    # Criar diretório de backup
    mkdir -p $BACKUP_DIR
    
    # Backup de configuração
    cp $INSTALL_DIR/.env $BACKUP_DIR/.env_$TIMESTAMP
    echo -e "${GREEN}✅ Arquivo .env${NC}"
    
    # Backup de logs
    mkdir -p $BACKUP_DIR/logs_$TIMESTAMP
    cp /var/log/whatsapp_rotation*.log $BACKUP_DIR/logs_$TIMESTAMP/ 2>/dev/null
    echo -e "${GREEN}✅ Logs${NC}"
    
    # Criar arquivo tar
    tar -czf $BACKUP_DIR/backup_$TIMESTAMP.tar.gz \
        $BACKUP_DIR/.env_$TIMESTAMP \
        $BACKUP_DIR/logs_$TIMESTAMP/
    
    echo ""
    echo -e "${GREEN}✅ Backup criado com sucesso!${NC}"
    echo "Localização: $BACKUP_DIR/backup_$TIMESTAMP.tar.gz"
    echo ""
}

# Função de restauração
restore() {
    if [ -z "$1" ]; then
        echo -e "${RED}❌ Especifique o arquivo de backup${NC}"
        echo "Uso: $0 restore <arquivo_backup>"
        exit 1
    fi
    
    BACKUP_FILE="$1"
    
    if [ ! -f "$BACKUP_FILE" ]; then
        echo -e "${RED}❌ Arquivo de backup não encontrado: $BACKUP_FILE${NC}"
        exit 1
    fi
    
    echo -e "${YELLOW}📥 Restaurando backup...${NC}"
    
    # Parar serviço
    echo "Parando serviço..."
    systemctl stop whatsapp-rotation.service
    
    # Extrair backup
    tar -xzf $BACKUP_FILE -C /
    
    # Restaurar permissões
    chown -R www-data:www-data $INSTALL_DIR
    
    # Iniciar serviço
    echo "Iniciando serviço..."
    systemctl start whatsapp-rotation.service
    
    echo ""
    echo -e "${GREEN}✅ Backup restaurado com sucesso!${NC}"
    echo ""
}

# Função para listar backups
list_backups() {
    echo -e "${YELLOW}📋 Backups disponíveis:${NC}"
    echo ""
    
    if [ ! -d "$BACKUP_DIR" ]; then
        echo "Nenhum backup encontrado."
        return
    fi
    
    ls -lh $BACKUP_DIR/backup_*.tar.gz 2>/dev/null | awk '{print $9, "(" $5 ")"}'
    
    if [ $? -ne 0 ]; then
        echo "Nenhum backup encontrado."
    fi
    echo ""
}

# Função para limpar backups antigos
cleanup() {
    echo -e "${YELLOW}🧹 Limpando backups com mais de 30 dias...${NC}"
    
    find $BACKUP_DIR -name "backup_*.tar.gz" -mtime +30 -delete
    
    echo -e "${GREEN}✅ Limpeza concluída!${NC}"
    echo ""
}

# Menu principal
case "${1:-}" in
    backup)
        backup
        ;;
    restore)
        restore "$2"
        ;;
    list)
        list_backups
        ;;
    cleanup)
        cleanup
        ;;
    *)
        echo "Uso: $0 {backup|restore|list|cleanup}"
        echo ""
        echo "Comandos:"
        echo "  backup              Criar novo backup"
        echo "  restore <arquivo>   Restaurar backup"
        echo "  list                Listar backups disponíveis"
        echo "  cleanup             Remover backups com mais de 30 dias"
        echo ""
        exit 1
        ;;
esac
