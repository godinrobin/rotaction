#!/usr/bin/env python3
"""
WhatsApp Number Rotation Automation - RPA Script (v2 - Com 2FA Interno)
Automatiza a troca de números de WhatsApp na página do Facebook
Recebe webhooks do Lovable e captura códigos via Uazapi
"""

import os
import json
import time
import logging
import re
from datetime import datetime
from typing import Optional, Dict, Any
from flask import Flask, request, jsonify
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import requests
import pyotp

# ==================== CONFIGURAÇÃO ====================

# Configurações de Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/whatsapp_rotation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configurações da Aplicação
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Credenciais e URLs (IMPORTANTE: Mude para variáveis de ambiente em produção!)
FACEBOOK_EMAIL = os.getenv('FACEBOOK_EMAIL', 'caiormdalcin@gmail.com')
FACEBOOK_PASSWORD = os.getenv('FACEBOOK_PASSWORD', 'D@lcin2023!')
FACEBOOK_PAGE_ID = os.getenv('FACEBOOK_PAGE_ID', '61579099648490')
FACEBOOK_2FA_SECRET = os.getenv('FACEBOOK_2FA_SECRET', '')
UAZAPI_URL = os.getenv('UAZAPI_URL', 'https://realbot.uazapi.com')
UAZAPI_TOKEN = os.getenv('UAZAPI_TOKEN', 'OCkCnqsZadJhdyPfciUFFabYiihcEDtBSYjtuNGPh2j2987VSY')

# URLs do Facebook
FACEBOOK_LOGIN_URL = 'https://www.facebook.com/login'
FACEBOOK_BUSINESS_URL = f'https://business.facebook.com/pages/{FACEBOOK_PAGE_ID}/settings'

# ==================== CLASSE PRINCIPAL ====================

class WhatsAppRotationBot:
    """Bot para automatizar rotação de números WhatsApp no Facebook"""
    
    def __init__(self):
        self.driver = None
        self.wait = None
        self.logger = logger
        
    def setup_driver(self):
        """Configura o Selenium WebDriver com Chrome"""
        try:
            chrome_options = Options()
            # Descomente a linha abaixo para modo headless em produção
            # chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--start-maximized')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.wait = WebDriverWait(self.driver, 20)
            self.logger.info('✅ WebDriver configurado com sucesso')
            return True
        except Exception as e:
            self.logger.error(f'❌ Erro ao configurar WebDriver: {str(e)}')
            return False
    
    def get_2fa_code_internal(self) -> Optional[str]:
        """Gera código 2FA internamente usando pyotp"""
        try:
            if not FACEBOOK_2FA_SECRET:
                self.logger.warning('⚠️ Chave secreta 2FA não configurada')
                return None
            
            self.logger.info('🔐 Gerando código 2FA internamente...')
            
            # Criar objeto TOTP com a chave secreta
            totp = pyotp.TOTP(FACEBOOK_2FA_SECRET)
            
            # Gerar código atual
            code = totp.now()
            
            self.logger.info(f'✅ Código 2FA gerado: {code}')
            return code
            
        except Exception as e:
            self.logger.error(f'❌ Erro ao gerar código 2FA: {str(e)}')
            return None
    
    def handle_2fa_prompt(self) -> bool:
        """Lida com prompt de 2FA do Facebook"""
        try:
            self.logger.info('🔐 Detectado prompt de 2FA')
            
            # Obter código 2FA gerado internamente
            code = self.get_2fa_code_internal()
            if not code:
                self.logger.error('❌ Falha ao gerar código 2FA')
                return False
            
            # Procurar campo de código 2FA
            # Pode estar em diferentes formatos dependendo da versão do Facebook
            try:
                code_input = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, "//input[@type='text' and @name='approvals_code']"))
                )
            except:
                try:
                    code_input = self.wait.until(
                        EC.presence_of_element_located((By.XPATH, "//input[@type='text' and contains(@placeholder, 'code')]"))
                    )
                except:
                    code_input = self.wait.until(
                        EC.presence_of_element_located((By.XPATH, "//input[@type='text'][1]"))
                    )
            
            code_input.clear()
            code_input.send_keys(code)
            self.logger.info(f'✅ Código 2FA inserido: {code}')
            
            time.sleep(1)
            
            # Procurar botão de confirmação
            try:
                confirm_button = self.driver.find_element(
                    By.XPATH, "//button[contains(text(), 'Confirmar')] | //button[contains(text(), 'Continue')] | //button[@type='submit']"
                )
                confirm_button.click()
                self.logger.info('✅ Código 2FA confirmado')
            except:
                # Tentar pressionar Enter
                code_input.send_keys('\n')
                self.logger.info('✅ Código 2FA enviado (Enter)')
            
            time.sleep(3)
            return True
            
        except Exception as e:
            self.logger.error(f'❌ Erro ao lidar com 2FA: {str(e)}')
            return False
    
    def login_facebook(self) -> bool:
        """Realiza login no Facebook"""
        try:
            self.logger.info('🔐 Iniciando login no Facebook...')
            self.driver.get(FACEBOOK_LOGIN_URL)
            time.sleep(2)
            
            # Preencher email
            email_field = self.wait.until(
                EC.presence_of_element_located((By.ID, 'email'))
            )
            email_field.clear()
            email_field.send_keys(FACEBOOK_EMAIL)
            self.logger.info('📧 Email inserido')
            
            # Preencher senha
            password_field = self.driver.find_element(By.ID, 'pass')
            password_field.clear()
            password_field.send_keys(FACEBOOK_PASSWORD)
            self.logger.info('🔑 Senha inserida')
            
            # Clicar em Login
            login_button = self.driver.find_element(By.NAME, 'login')
            login_button.click()
            self.logger.info('🚀 Clicando em Login...')
            
            # Aguardar carregamento
            time.sleep(5)
            
            # Verificar se há prompt de 2FA
            try:
                # Procurar por elementos comuns de 2FA
                self.driver.find_element(By.XPATH, "//input[@type='text' and @name='approvals_code']") or \
                self.driver.find_element(By.XPATH, "//input[@type='text' and contains(@placeholder, 'code')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'authentication')] | //span[contains(text(), 'código')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), '2FA')] | //span[contains(text(), 'two-factor')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'security code')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'código de segurança')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'Insira o código')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'Enter the code')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'verificação')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'verification')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'autenticação')]") or \
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'authentication')]")
                
                self.logger.info('🔐 Detectado prompt de 2FA')
                if not self.handle_2fa_prompt():
                    self.logger.error('❌ Falha ao processar 2FA')
                    return False
                
                time.sleep(3)
            except:
                # Sem 2FA, continuar normalmente
                pass
            
            # Verificar se login foi bem-sucedido
            if 'login' not in self.driver.current_url.lower():
                self.logger.info('✅ Login realizado com sucesso')
                return True
            else:
                self.logger.error('❌ Falha no login - Ainda na página de login')
                return False
                
        except Exception as e:
            self.logger.error(f'❌ Erro durante login: {str(e)}')
            return False
    
    def navigate_to_settings(self) -> bool:
        """Navega para as configurações de WhatsApp da página"""
        try:
            self.logger.info('🔧 Navegando para configurações de WhatsApp...')
            self.driver.get(FACEBOOK_BUSINESS_URL)
            time.sleep(3)
            
            # Procurar pela seção de WhatsApp
            self.logger.info('🔍 Procurando pela seção de WhatsApp...')
            time.sleep(2)
            
            return True
        except Exception as e:
            self.logger.error(f'❌ Erro ao navegar para configurações: {str(e)}')
            return False
    
    def connect_new_number(self, new_number: str) -> bool:
        """Conecta um novo número de WhatsApp"""
        try:
            self.logger.info(f'📱 Conectando novo número: {new_number}')
            
            # Procurar botão "Conectar outro número"
            connect_button = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Conectar')]"))
            )
            connect_button.click()
            self.logger.info('✅ Botão "Conectar" clicado')
            
            time.sleep(2)
            
            # Preencher número
            number_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='tel']"))
            )
            number_input.clear()
            number_input.send_keys(new_number)
            self.logger.info(f'✅ Número inserido: {new_number}')
            
            time.sleep(1)
            
            # Marcar como principal
            primary_checkbox = self.driver.find_element(
                By.XPATH, "//input[@type='checkbox' and contains(@aria-label, 'principal')]"
            )
            if not primary_checkbox.is_selected():
                primary_checkbox.click()
                self.logger.info('✅ Marcado como principal')
            
            time.sleep(1)
            
            # Enviar código
            send_code_button = self.driver.find_element(
                By.XPATH, "//button[contains(text(), 'Enviar')]"
            )
            send_code_button.click()
            self.logger.info('📤 Código de verificação solicitado')
            
            return True
        except Exception as e:
            self.logger.error(f'❌ Erro ao conectar número: {str(e)}')
            return False
    
    def get_verification_code_from_uazapi(self, phone_number: str, timeout: int = 60) -> Optional[str]:
        """Obtém o código de verificação da Uazapi"""
        try:
            self.logger.info(f'🔍 Buscando código de verificação para {phone_number}...')
            
            # Formatar número para Uazapi (adicionar @s.whatsapp.net)
            chat_id = f"{phone_number}@s.whatsapp.net"
            
            # Fazer requisição para Uazapi
            url = f"{UAZAPI_URL}/message/find"
            headers = {
                "token": UAZAPI_TOKEN,
                "Content-Type": "application/json"
            }
            payload = {
                "chatid": chat_id,
                "limit": 10,
                "offset": 0
            }
            
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                try:
                    response = requests.post(url, json=payload, headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        messages = response.json().get('data', {}).get('messages', [])
                        
                        # Procurar por mensagens com código (números de 6 dígitos)
                        for message in messages:
                            text = message.get('body', '')
                            # Procurar por padrão de código: 6 dígitos
                            match = re.search(r'\b(\d{6})\b', text)
                            if match:
                                code = match.group(1)
                                self.logger.info(f'✅ Código encontrado: {code}')
                                return code
                    
                    self.logger.info(f'⏳ Aguardando código... ({int(time.time() - start_time)}s)')
                    time.sleep(5)
                    
                except requests.exceptions.RequestException as e:
                    self.logger.warning(f'⚠️ Erro ao consultar Uazapi: {str(e)}')
                    time.sleep(5)
            
            self.logger.error(f'❌ Timeout ao aguardar código (limite: {timeout}s)')
            return None
            
        except Exception as e:
            self.logger.error(f'❌ Erro ao buscar código: {str(e)}')
            return None
    
    def enter_verification_code(self, code: str) -> bool:
        """Insere o código de verificação no Facebook"""
        try:
            self.logger.info(f'🔐 Inserindo código de verificação: {code}')
            
            # Procurar campo de código
            code_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='text' and @placeholder='Código']"))
            )
            code_input.clear()
            code_input.send_keys(code)
            self.logger.info('✅ Código inserido')
            
            time.sleep(1)
            
            # Clicar em confirmar
            confirm_button = self.driver.find_element(
                By.XPATH, "//button[contains(text(), 'Confirmar')]"
            )
            confirm_button.click()
            self.logger.info('✅ Código confirmado')
            
            time.sleep(3)
            return True
            
        except Exception as e:
            self.logger.error(f'❌ Erro ao inserir código: {str(e)}')
            return False
    
    def remove_old_number(self, old_number: str) -> bool:
        """Remove o número antigo da página"""
        try:
            self.logger.info(f'🗑️ Removendo número antigo: {old_number}')
            
            # Procurar o número antigo na lista
            number_element = self.wait.until(
                EC.presence_of_element_located((By.XPATH, f"//span[contains(text(), '{old_number}')]"))
            )
            
            # Procurar botão de remover próximo ao número
            remove_button = number_element.find_element(
                By.XPATH, "../..//button[contains(text(), 'Remover')]"
            )
            remove_button.click()
            self.logger.info('✅ Botão remover clicado')
            
            time.sleep(2)
            
            # Confirmar remoção
            confirm_button = self.driver.find_element(
                By.XPATH, "//button[contains(text(), 'Confirmar')]"
            )
            confirm_button.click()
            self.logger.info('✅ Número removido com sucesso')
            
            return True
            
        except Exception as e:
            self.logger.error(f'❌ Erro ao remover número: {str(e)}')
            return False
    
    def execute_rotation(self, new_number: str, old_number: str) -> Dict[str, Any]:
        """Executa o fluxo completo de rotação"""
        try:
            self.logger.info('=' * 60)
            self.logger.info(f'🔄 INICIANDO ROTAÇÃO DE NÚMEROS')
            self.logger.info(f'Número novo: {new_number}')
            self.logger.info(f'Número antigo: {old_number}')
            self.logger.info('=' * 60)
            
            # Setup do driver
            if not self.setup_driver():
                return {'success': False, 'error': 'Falha ao configurar WebDriver'}
            
            # Login
            if not self.login_facebook():
                self.driver.quit()
                return {'success': False, 'error': 'Falha no login do Facebook'}
            
            # Navegar para configurações
            if not self.navigate_to_settings():
                self.driver.quit()
                return {'success': False, 'error': 'Falha ao navegar para configurações'}
            
            # Conectar novo número
            if not self.connect_new_number(new_number):
                self.driver.quit()
                return {'success': False, 'error': 'Falha ao conectar novo número'}
            
            # Obter código de verificação
            code = self.get_verification_code_from_uazapi(new_number, timeout=120)
            if not code:
                self.driver.quit()
                return {'success': False, 'error': 'Falha ao obter código de verificação'}
            
            # Inserir código
            if not self.enter_verification_code(code):
                self.driver.quit()
                return {'success': False, 'error': 'Falha ao inserir código de verificação'}
            
            # Remover número antigo
            if not self.remove_old_number(old_number):
                self.logger.warning('⚠️ Falha ao remover número antigo, mas novo número foi conectado')
            
            self.driver.quit()
            
            self.logger.info('=' * 60)
            self.logger.info('✅ ROTAÇÃO CONCLUÍDA COM SUCESSO!')
            self.logger.info('=' * 60)
            
            return {
                'success': True,
                'message': 'Rotação concluída com sucesso',
                'new_number': new_number,
                'old_number': old_number,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f'❌ Erro geral na rotação: {str(e)}')
            if self.driver:
                self.driver.quit()
            return {'success': False, 'error': str(e)}

# ==================== ROTAS FLASK ====================

bot = WhatsAppRotationBot()

@app.route('/webhook/whatsapp-rotation', methods=['POST'])
def webhook_whatsapp_rotation():
    """
    Endpoint para receber webhooks do Lovable
    Espera JSON com estrutura:
    {
        "event": "instance_rotation",
        "reason": "limit_reached",
        "old_instance": {
            "phone": "5527981087007"
        },
        "new_instance": {
            "phone": "5527999999999"
        }
    }
    """
    try:
        data = request.get_json()
        logger.info(f'📨 Webhook recebido: {json.dumps(data, indent=2)}')
        
        # Validar dados
        if not data or 'old_instance' not in data or 'new_instance' not in data:
            logger.error('❌ Dados inválidos no webhook')
            return jsonify({'error': 'Dados inválidos'}), 400
        
        old_phone = data['old_instance'].get('phone', '')
        new_phone = data['new_instance'].get('phone', '')
        
        if not old_phone or not new_phone:
            logger.error('❌ Números de telefone não encontrados')
            return jsonify({'error': 'Números de telefone inválidos'}), 400
        
        # Executar rotação em thread separada para não bloquear webhook
        import threading
        thread = threading.Thread(
            target=bot.execute_rotation,
            args=(new_phone, old_phone)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'status': 'processing',
            'message': 'Rotação iniciada',
            'new_number': new_phone,
            'old_number': old_phone
        }), 202
        
    except Exception as e:
        logger.error(f'❌ Erro ao processar webhook: {str(e)}')
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Verificação de saúde da aplicação"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'WhatsApp Rotation Automation'
    }), 200

@app.route('/', methods=['GET'])
def index():
    """Página inicial"""
    return jsonify({
        'service': 'WhatsApp Rotation Automation RPA',
        'version': '2.0.0',
        'status': 'running',
        'webhook_endpoint': '/webhook/whatsapp-rotation',
        'health_check': '/health',
        '2fa_method': 'Internal (pyotp)'
    }), 200

# ==================== EXECUÇÃO ====================

if __name__ == '__main__':
    logger.info('🚀 Iniciando WhatsApp Rotation Automation Bot v2...')
    logger.info(f'Facebook Page ID: {FACEBOOK_PAGE_ID}')
    logger.info(f'Uazapi URL: {UAZAPI_URL}')
    logger.info(f'2FA Method: Internal (pyotp)')
    
    # Executar Flask
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        threaded=True
    )
