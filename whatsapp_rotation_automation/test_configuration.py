#!/usr/bin/env python3
"""
Script de Teste - Valida configurações antes de iniciar o serviço
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

print("=" * 60)
print("🧪 TESTE DE CONFIGURAÇÃO - WhatsApp Rotation Automation")
print("=" * 60)
print()

# Cores para output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'

errors = []
warnings = []
success_count = 0

# ==================== TESTE 1: Variáveis de Ambiente ====================
print("📋 TESTE 1: Variáveis de Ambiente")
print("-" * 60)

required_vars = {
    'FACEBOOK_EMAIL': 'Email do Facebook',
    'FACEBOOK_PASSWORD': 'Senha do Facebook',
    'FACEBOOK_PAGE_ID': 'ID da Página do Facebook',
    'UAZAPI_URL': 'URL da Uazapi',
    'UAZAPI_TOKEN': 'Token da Uazapi'
}

for var, description in required_vars.items():
    value = os.getenv(var)
    if value:
        # Mascarar valores sensíveis
        if 'PASSWORD' in var or 'TOKEN' in var:
            display_value = value[:10] + '...' if len(value) > 10 else '***'
        else:
            display_value = value
        print(f"{GREEN}✅{RESET} {description}: {display_value}")
        success_count += 1
    else:
        print(f"{RED}❌{RESET} {description}: NÃO CONFIGURADO")
        errors.append(f"Variável {var} não configurada")

print()

# ==================== TESTE 2: Conectividade ====================
print("🌐 TESTE 2: Conectividade")
print("-" * 60)

# Teste 2.1: Facebook
print("Testando acesso ao Facebook...")
try:
    response = requests.get('https://www.facebook.com', timeout=5)
    if response.status_code == 200:
        print(f"{GREEN}✅{RESET} Facebook está acessível")
        success_count += 1
    else:
        print(f"{YELLOW}⚠️{RESET} Facebook retornou status {response.status_code}")
        warnings.append(f"Facebook status: {response.status_code}")
except Exception as e:
    print(f"{RED}❌{RESET} Erro ao acessar Facebook: {str(e)}")
    errors.append(f"Facebook inacessível: {str(e)}")

# Teste 2.2: Uazapi
print("Testando acesso à Uazapi...")
uazapi_url = os.getenv('UAZAPI_URL')
if uazapi_url:
    try:
        response = requests.get(uazapi_url, timeout=5)
        print(f"{GREEN}✅{RESET} Uazapi está acessível")
        success_count += 1
    except Exception as e:
        print(f"{RED}❌{RESET} Erro ao acessar Uazapi: {str(e)}")
        errors.append(f"Uazapi inacessível: {str(e)}")
else:
    print(f"{RED}❌{RESET} UAZAPI_URL não configurada")
    errors.append("UAZAPI_URL não configurada")

print()

# ==================== TESTE 3: Credenciais Uazapi ====================
print("🔐 TESTE 3: Credenciais Uazapi")
print("-" * 60)

uazapi_url = os.getenv('UAZAPI_URL')
uazapi_token = os.getenv('UAZAPI_TOKEN')

if uazapi_url and uazapi_token:
    try:
        headers = {
            "token": uazapi_token,
            "Content-Type": "application/json"
        }
        response = requests.get(
            f"{uazapi_url}/instance/list",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"{GREEN}✅{RESET} Token da Uazapi é válido")
            success_count += 1
            
            # Mostrar instâncias
            try:
                data = response.json()
                instances = data.get('data', [])
                print(f"   Instâncias encontradas: {len(instances)}")
                for instance in instances[:3]:  # Mostrar apenas 3 primeiras
                    phone = instance.get('phone', 'N/A')
                    name = instance.get('name', 'N/A')
                    print(f"   - {name}: {phone}")
            except:
                pass
        else:
            print(f"{RED}❌{RESET} Token inválido (status: {response.status_code})")
            errors.append(f"Token Uazapi inválido: {response.status_code}")
    except Exception as e:
        print(f"{RED}❌{RESET} Erro ao validar token: {str(e)}")
        errors.append(f"Erro ao validar token: {str(e)}")
else:
    print(f"{RED}❌{RESET} Credenciais Uazapi não configuradas")
    errors.append("Credenciais Uazapi não configuradas")

print()

# ==================== TESTE 4: Dependências Python ====================
print("🐍 TESTE 4: Dependências Python")
print("-" * 60)

required_packages = {
    'flask': 'Flask',
    'selenium': 'Selenium',
    'requests': 'Requests',
    'dotenv': 'Python-dotenv'
}

for package, name in required_packages.items():
    try:
        __import__(package)
        print(f"{GREEN}✅{RESET} {name} instalado")
        success_count += 1
    except ImportError:
        print(f"{RED}❌{RESET} {name} não instalado")
        errors.append(f"{name} não instalado")

print()

# ==================== TESTE 5: Chrome/Chromium ====================
print("🌐 TESTE 5: Chrome/Chromium")
print("-" * 60)

import shutil

chrome_paths = [
    '/usr/bin/chromium-browser',
    '/usr/bin/chromium',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable'
]

chrome_found = False
for path in chrome_paths:
    if shutil.which(path):
        print(f"{GREEN}✅{RESET} Chrome encontrado em: {path}")
        chrome_found = True
        success_count += 1
        break

if not chrome_found:
    print(f"{RED}❌{RESET} Chrome/Chromium não encontrado")
    errors.append("Chrome/Chromium não instalado")

print()

# ==================== TESTE 6: Chromedriver ====================
print("🔧 TESTE 6: Chromedriver")
print("-" * 60)

chromedriver_paths = [
    '/usr/bin/chromedriver',
    '/usr/local/bin/chromedriver',
    shutil.which('chromedriver')
]

chromedriver_found = False
for path in chromedriver_paths:
    if path and shutil.which(path):
        print(f"{GREEN}✅{RESET} Chromedriver encontrado em: {path}")
        chromedriver_found = True
        success_count += 1
        break

if not chromedriver_found:
    print(f"{YELLOW}⚠️{RESET} Chromedriver não encontrado (será instalado automaticamente)")
    warnings.append("Chromedriver pode precisar de instalação manual")

print()

# ==================== RESUMO ====================
print("=" * 60)
print("📊 RESUMO DOS TESTES")
print("=" * 60)
print(f"{GREEN}✅ Sucessos: {success_count}{RESET}")
print(f"{RED}❌ Erros: {len(errors)}{RESET}")
print(f"{YELLOW}⚠️ Avisos: {len(warnings)}{RESET}")
print()

if errors:
    print(f"{RED}ERROS ENCONTRADOS:{RESET}")
    for i, error in enumerate(errors, 1):
        print(f"  {i}. {error}")
    print()

if warnings:
    print(f"{YELLOW}AVISOS:{RESET}")
    for i, warning in enumerate(warnings, 1):
        print(f"  {i}. {warning}")
    print()

# ==================== CONCLUSÃO ====================
print("=" * 60)
if not errors:
    print(f"{GREEN}✅ TODAS AS CONFIGURAÇÕES ESTÃO OK!{RESET}")
    print("Você pode iniciar o serviço com:")
    print("  sudo systemctl start whatsapp-rotation.service")
    sys.exit(0)
else:
    print(f"{RED}❌ EXISTEM ERROS QUE PRECISAM SER CORRIGIDOS{RESET}")
    print("Por favor, corrija os erros acima e tente novamente.")
    sys.exit(1)
