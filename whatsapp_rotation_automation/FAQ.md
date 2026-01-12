# ❓ FAQ - WhatsApp Rotation Automation RPA

## 🎯 Perguntas Frequentes

---

## 1️⃣ Instalação e Configuração

### P: Como instalar no VPS?
**R:** Execute o script de instalação:
```bash
sudo bash install.sh
```
Ele configura tudo automaticamente.

### P: Preciso de um domínio?
**R:** Não obrigatoriamente. Você pode usar o IP do VPS:
```
https://seu-ip-vps/webhook/whatsapp-rotation
```
Mas é recomendado usar um domínio com SSL.

### P: Como configurar um domínio?
**R:** Consulte o guia `SETUP_SSL.md` para configurar com Let's Encrypt.

### P: Posso usar sem SSL/HTTPS?
**R:** Tecnicamente sim, mas o Lovable pode rejeitar webhooks HTTP. Use HTTPS.

---

## 2️⃣ Configuração de Credenciais

### P: Onde coloco minhas credenciais?
**R:** No arquivo `.env`:
```bash
sudo nano /opt/whatsapp-rotation/.env
```

### P: Minhas credenciais são seguras?
**R:** Sim! Estão armazenadas apenas no servidor, não no código.

### P: Posso mudar as credenciais depois?
**R:** Sim, edite o `.env` e reinicie:
```bash
sudo systemctl restart whatsapp-rotation.service
```

### P: E se esquecer a senha do Facebook?
**R:** Recupere em facebook.com/login/identify. Depois atualize no `.env`.

---

## 3️⃣ 2FA - Autenticação de Dois Fatores

### P: Como funciona o 2FA?
**R:** O script consulta automaticamente `2fa.live` para obter o código.

### P: Preciso fazer algo no 2fa.live?
**R:** Não! Você coloca o código lá normalmente, e o script pega automaticamente.

### P: E se não tiver 2FA ativado?
**R:** Funciona normalmente sem problemas.

### P: Posso desativar 2FA?
**R:** Sim, mas não é recomendado por segurança.

### P: Qual é o timeout para 2FA?
**R:** 120 segundos. Se passar disso, a rotação falha.

---

## 4️⃣ Webhook e Lovable

### P: Qual é a URL do webhook?
**R:** `https://seu-dominio.com/webhook/whatsapp-rotation`

### P: Como testar o webhook?
**R:** Use curl:
```bash
curl -X POST https://seu-dominio.com/webhook/whatsapp-rotation \
  -H "Content-Type: application/json" \
  -d '{
    "event": "instance_rotation",
    "old_instance": {"phone": "5527981087007"},
    "new_instance": {"phone": "5527999999999"}
  }'
```

### P: O webhook retorna 202?
**R:** Sim! Significa que foi aceito e está processando em background.

### P: Como saber se o webhook funcionou?
**R:** Verifique os logs:
```bash
sudo tail -f /var/log/whatsapp_rotation.log
```

### P: Posso chamar o webhook manualmente?
**R:** Sim, para testar. Mas normalmente é o Lovable que chama.

---

## 5️⃣ Uazapi e Captura de Código

### P: Como funciona a captura de código?
**R:** O script consulta a Uazapi para obter mensagens recebidas.

### P: Preciso fazer algo na Uazapi?
**R:** Não! Apenas ter o token configurado.

### P: Qual é o timeout para capturar código?
**R:** 120 segundos. Tempo suficiente para o Facebook enviar.

### P: E se o código não for capturado?
**R:** Verifique:
1. Token da Uazapi está correto?
2. Número está conectado na Uazapi?
3. Mensagem chegou no WhatsApp?

### P: Posso capturar código de outro usuário?
**R:** Não! O script filtra apenas o número específico.

---

## 6️⃣ Facebook e Rotação

### P: Qual é a URL da página de configurações?
**R:** `https://business.facebook.com/pages/{PAGE_ID}/settings`

### P: Como encontrar o PAGE_ID?
**R:** Na URL da sua página: `facebook.com/pages/{PAGE_ID}`

### P: O script consegue encontrar os botões?
**R:** Sim, usa XPath para encontrar elementos.

### P: E se o Facebook mudar a interface?
**R:** O script pode precisar de ajustes. Avise para atualizar.

### P: Posso conectar múltiplas páginas?
**R:** Atualmente, o script suporta uma página. Para múltiplas, seria necessário modificar.

### P: Quanto tempo leva a rotação?
**R:** Normalmente 2-3 minutos (login + conexão + código).

---

## 7️⃣ Monitoramento e Logs

### P: Onde estão os logs?
**R:** Em `/var/log/whatsapp_rotation*.log`

### P: Como ver logs em tempo real?
**R:** 
```bash
sudo tail -f /var/log/whatsapp_rotation.log
```

### P: Posso limpar os logs?
**R:** Sim, mas recomenda-se manter para auditoria.

### P: Os logs são muito grandes?
**R:** Configure rotação em `/etc/logrotate.d/whatsapp-rotation`

---

## 8️⃣ Problemas Comuns

### P: Serviço não inicia
**R:** Verifique:
```bash
sudo systemctl status whatsapp-rotation.service
sudo journalctl -u whatsapp-rotation.service -n 50
```

### P: Erro "Connection refused"
**R:** Nginx não está rodando:
```bash
sudo systemctl restart nginx
```

### P: Erro "Invalid token"
**R:** Token da Uazapi está errado. Atualize no `.env`.

### P: Erro "Chrome not found"
**R:** Chrome não foi instalado. Execute:
```bash
sudo apt-get install -y chromium-browser chromium-chromedriver
```

### P: Erro "Facebook login failed"
**R:** Verifique:
1. Email está correto?
2. Senha está correta?
3. Conta não está bloqueada?
4. 2FA está funcionando?

### P: Código não é inserido
**R:** Pode ser que o Facebook mudou a interface. Avise para atualizar.

### P: Número antigo não é removido
**R:** O novo número foi conectado, mas a remoção falhou. Remova manualmente.

---

## 9️⃣ Performance e Recursos

### P: Quanto de CPU/RAM consome?
**R:** ~50-100MB de RAM, CPU baixa quando ocioso.

### P: Pode rodar em um VPS pequeno?
**R:** Sim! Funciona bem em VPS com 512MB RAM.

### P: Quantas rotações por dia pode fazer?
**R:** Ilimitado! Cada uma leva ~3 minutos.

### P: Pode processar múltiplos webhooks simultâneos?
**R:** Sim! Usa threading para processar em paralelo.

---

## 🔟 Segurança

### P: Minhas credenciais são seguras?
**R:** Sim! Armazenadas apenas no servidor, não no código.

### P: Posso confiar no 2fa.live?
**R:** É um serviço confiável para captura de 2FA. Você controla.

### P: E se alguém acessar meu servidor?
**R:** Teriam acesso às credenciais. Use firewall e SSH seguro.

### P: Preciso de SSL/HTTPS?
**R:** Sim! Protege dados em trânsito.

### P: Posso usar um proxy?
**R:** Sim, configure em variáveis de ambiente.

---

## 1️⃣1️⃣ Backup e Restauração

### P: Como fazer backup?
**R:**
```bash
sudo bash /opt/whatsapp-rotation/backup_restore.sh backup
```

### P: Como restaurar?
**R:**
```bash
sudo bash /opt/whatsapp-rotation/backup_restore.sh restore <arquivo>
```

### P: Backups são automáticos?
**R:** Não, mas você pode agendar com cron.

---

## 1️⃣2️⃣ Suporte e Ajuda

### P: O que fazer se tiver um problema?
**R:** 
1. Verifique os logs
2. Consulte este FAQ
3. Consulte o GUIA_INSTALACAO.md
4. Teste o webhook manualmente

### P: Posso modificar o script?
**R:** Sim! É código aberto para você.

### P: Como atualizar o script?
**R:** Baixe a versão nova e substitua.

### P: Preciso reiniciar para atualizar?
**R:** Sim:
```bash
sudo systemctl restart whatsapp-rotation.service
```

---

## 📞 Contato

Se tiver dúvidas não listadas aqui, consulte:
- `GUIA_INSTALACAO.md` - Guia completo
- `README.md` - Visão geral
- `SETUP_SSL.md` - Configuração SSL
- Logs da aplicação

---

**Desenvolvido com ❤️ para facilitar sua vida**
