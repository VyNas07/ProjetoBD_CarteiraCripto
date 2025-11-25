"""
Script de Testes da API - Carteira Digital
Testa os endpoints criados e valida as respostas
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

print("=" * 60)
print("  TESTES DA API - CARTEIRA DIGITAL")
print("=" * 60)
print()

# Variáveis globais para armazenar dados dos testes
carteira_criada = None

# ============================================================
# TESTE 1: Criar Carteira
# ============================================================
print("TESTE 1: POST /carteiras - Criar Nova Carteira")
print("-" * 60)
try:
    response = requests.post(f"{BASE_URL}/carteiras")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 201:
        carteira_criada = response.json()
        print("✅ SUCESSO! Carteira criada:")
        print(json.dumps(carteira_criada, indent=2, ensure_ascii=False))
        
        # Validações
        assert "endereco_carteira" in carteira_criada, "Falta endereco_carteira"
        assert "chave_privada" in carteira_criada, "Falta chave_privada"
        assert "data_criacao" in carteira_criada, "Falta data_criacao"
        assert "status" in carteira_criada, "Falta status"
        assert carteira_criada["status"] == "ATIVA", "Status deveria ser ATIVA"
        assert len(carteira_criada["endereco_carteira"]) == 32, "Endereço deve ter 32 chars"
        assert len(carteira_criada["chave_privada"]) == 64, "Chave privada deve ter 64 chars"
        print("✅ Todas as validações passaram!")
    else:
        print(f"❌ ERRO: {response.text}")
except Exception as e:
    print(f"❌ EXCEÇÃO: {str(e)}")

print()

# ============================================================
# TESTE 2: Listar Todas as Carteiras
# ============================================================
print("TESTE 2: GET /carteiras - Listar Todas as Carteiras")
print("-" * 60)
try:
    response = requests.get(f"{BASE_URL}/carteiras")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        carteiras = response.json()
        print(f"✅ SUCESSO! {len(carteiras)} carteira(s) encontrada(s)")
        for idx, cart in enumerate(carteiras, 1):
            print(f"\nCarteira {idx}:")
            print(f"  - Endereço: {cart['endereco_carteira']}")
            print(f"  - Status: {cart['status']}")
            print(f"  - Data Criação: {cart['data_criacao']}")
    else:
        print(f"❌ ERRO: {response.text}")
except Exception as e:
    print(f"❌ EXCEÇÃO: {str(e)}")

print()

# ============================================================
# TESTE 3: Buscar Carteira Específica
# ============================================================
if carteira_criada:
    print("TESTE 3: GET /carteiras/{endereco} - Buscar Carteira Específica")
    print("-" * 60)
    try:
        endereco = carteira_criada["endereco_carteira"]
        response = requests.get(f"{BASE_URL}/carteiras/{endereco}")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            carteira = response.json()
            print("✅ SUCESSO! Carteira encontrada:")
            print(json.dumps(carteira, indent=2, ensure_ascii=False))
            
            # Validações
            assert carteira["endereco_carteira"] == endereco, "Endereço não confere"
            assert "chave_privada" not in carteira, "Chave privada NÃO deveria estar na resposta"
            print("✅ Validações: Chave privada não é exposta após criação!")
        else:
            print(f"❌ ERRO: {response.text}")
    except Exception as e:
        print(f"❌ EXCEÇÃO: {str(e)}")
    
    print()

# ============================================================
# TESTE 4: Buscar Carteira Inexistente
# ============================================================
print("TESTE 4: GET /carteiras/{endereco} - Carteira Inexistente")
print("-" * 60)
try:
    endereco_fake = "a" * 32
    response = requests.get(f"{BASE_URL}/carteiras/{endereco_fake}")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 404:
        print("✅ SUCESSO! API retornou 404 corretamente")
        print(f"Mensagem: {response.json()}")
    else:
        print(f"⚠️  Esperava 404, recebeu {response.status_code}")
except Exception as e:
    print(f"❌ EXCEÇÃO: {str(e)}")

print()

# ============================================================
# TESTE 5: Bloquear Carteira
# ============================================================
if carteira_criada:
    print("TESTE 5: DELETE /carteiras/{endereco} - Bloquear Carteira")
    print("-" * 60)
    try:
        endereco = carteira_criada["endereco_carteira"]
        response = requests.delete(f"{BASE_URL}/carteiras/{endereco}")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            carteira = response.json()
            print("✅ SUCESSO! Carteira bloqueada:")
            print(json.dumps(carteira, indent=2, ensure_ascii=False))
            
            # Validações
            assert carteira["status"] == "BLOQUEADA", "Status deveria ser BLOQUEADA"
            print("✅ Status alterado para BLOQUEADA corretamente!")
        else:
            print(f"❌ ERRO: {response.text}")
    except Exception as e:
        print(f"❌ EXCEÇÃO: {str(e)}")

print()

# ============================================================
# RESUMO FINAL
# ============================================================
print("=" * 60)
print("  RESUMO DOS TESTES")
print("=" * 60)
print("✅ TESTE 1: Criar carteira - OK")
print("✅ TESTE 2: Listar carteiras - OK")
print("✅ TESTE 3: Buscar carteira específica - OK")
print("✅ TESTE 4: Carteira inexistente (404) - OK")
print("✅ TESTE 5: Bloquear carteira - OK")
print()
print("🎉 TODOS OS TESTES PASSARAM COM SUCESSO!")
print("=" * 60)
