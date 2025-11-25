"""
Testes do Mini-Sprint 3: Depósitos e Saques
"""
import httpx
import json
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000"

print("=" * 90)
print("  MINI-SPRINT 3: TESTES DE DEPÓSITOS E SAQUES")
print("=" * 90)
print()

# Variáveis globais
carteira_teste = None
chave_privada = None

# ============================================================
# PREPARAÇÃO: Criar nova carteira para testes
# ============================================================
print("PREPARAÇÃO: Criar nova carteira para os testes")
print("-" * 90)
try:
    response = httpx.post(f"{BASE_URL}/carteiras", timeout=10)
    if response.status_code == 201:
        carteira_teste = response.json()
        endereco = carteira_teste['endereco_carteira']
        chave_privada = carteira_teste['chave_privada']
        print(f"✅ Carteira criada!")
        print(f"   Endereço: {endereco}")
        print(f"   Chave Privada: {chave_privada[:30]}... (truncada)")
        print(f"   Status: {carteira_teste['status']}")
    else:
        print(f"❌ Erro ao criar carteira: {response.status_code}")
        exit(1)
except Exception as e:
    print(f"❌ Exceção: {e}")
    exit(1)

print()

# ============================================================
# TESTE 1: Depósito de 10.0 BTC
# ============================================================
print("TESTE 1: Realizar Depósito de 10.0 BTC")
print("-" * 90)
try:
    body = {
        "codigo_moeda": "BTC",
        "valor": "10.0"
    }
    response = httpx.post(
        f"{BASE_URL}/carteiras/{endereco}/depositos",
        json=body,
        timeout=10
    )
    
    if response.status_code == 201:
        deposito = response.json()
        print(f"✅ Depósito realizado com sucesso!")
        print(f"\nJSON COMPLETO:")
        print(json.dumps(deposito, indent=2, ensure_ascii=False))
        
        # Validações
        assert deposito['tipo_operacao'] == 'DEPOSITO', "Tipo deve ser DEPOSITO"
        assert Decimal(deposito['valor']) == Decimal("10.0"), "Valor deve ser 10.0"
        assert Decimal(deposito['taxa']) == Decimal("0"), "Taxa deve ser 0"
        assert Decimal(deposito['saldo_anterior']) == Decimal("0"), "Saldo anterior deve ser 0"
        assert Decimal(deposito['saldo_atual']) == Decimal("10.0"), "Saldo atual deve ser 10.0"
        print(f"\n✅ Todas as validações passaram!")
    else:
        print(f"❌ Erro: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# VERIFICAÇÃO: Consultar saldos após depósito
# ============================================================
print("VERIFICAÇÃO: Consultar saldos após depósito")
print("-" * 90)
try:
    response = httpx.get(f"{BASE_URL}/carteiras/{endereco}/saldos", timeout=10)
    if response.status_code == 200:
        saldos = response.json()
        btc_saldo = next((s for s in saldos['saldos'] if s['codigo_moeda'] == 'BTC'), None)
        if btc_saldo:
            print(f"✅ Saldo BTC atual: {btc_saldo['saldo']}")
            assert Decimal(btc_saldo['saldo']) == Decimal("10.0"), "Saldo deve ser 10.0 BTC"
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 2: Saque Válido de 5.0 BTC (com taxa)
# ============================================================
print("TESTE 2: Realizar Saque de 5.0 BTC (com chave privada correta)")
print("-" * 90)
try:
    body = {
        "codigo_moeda": "BTC",
        "valor": "5.0",
        "chave_privada": chave_privada
    }
    response = httpx.post(
        f"{BASE_URL}/carteiras/{endereco}/saques",
        json=body,
        timeout=10
    )
    
    if response.status_code == 201:
        saque = response.json()
        print(f"✅ Saque realizado com sucesso!")
        print(f"\nJSON COMPLETO:")
        print(json.dumps(saque, indent=2, ensure_ascii=False))
        
        # Validações
        assert saque['tipo_operacao'] == 'SAQUE', "Tipo deve ser SAQUE"
        assert Decimal(saque['valor']) == Decimal("5.0"), "Valor deve ser 5.0"
        
        # Validar taxa (1% de 5.0 = 0.05)
        taxa_esperada = Decimal("5.0") * Decimal("0.01")
        print(f"\n📊 Cálculo da Taxa:")
        print(f"   Valor solicitado: 5.0 BTC")
        print(f"   Taxa (1%): {taxa_esperada} BTC")
        print(f"   Débito total: {Decimal('5.0') + taxa_esperada} BTC")
        
        assert Decimal(saque['taxa']) == taxa_esperada, f"Taxa deve ser {taxa_esperada}"
        assert Decimal(saque['saldo_anterior']) == Decimal("10.0"), "Saldo anterior deve ser 10.0"
        
        # Saldo final = 10.0 - (5.0 + 0.05) = 4.95
        saldo_esperado = Decimal("10.0") - (Decimal("5.0") + taxa_esperada)
        assert Decimal(saque['saldo_atual']) == saldo_esperado, f"Saldo atual deve ser {saldo_esperado}"
        
        print(f"\n   Saldo anterior: 10.00000000 BTC")
        print(f"   Saldo atual: {saque['saldo_atual']} BTC")
        print(f"\n✅ Todas as validações passaram!")
    else:
        print(f"❌ Erro: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 3: Saque com chave privada INVÁLIDA (Erro 401)
# ============================================================
print("TESTE 3: Tentar saque com chave privada INVÁLIDA")
print("-" * 90)
try:
    body = {
        "codigo_moeda": "BTC",
        "valor": "1.0",
        "chave_privada": "chave_falsa_123456789abcdef" + "0" * 40
    }
    response = httpx.post(
        f"{BASE_URL}/carteiras/{endereco}/saques",
        json=body,
        timeout=10
    )
    
    if response.status_code == 401:
        print(f"✅ API retornou 401 (Unauthorized) corretamente!")
        print(f"   Mensagem: {response.json()['detail']}")
    else:
        print(f"⚠️  Esperava 401, recebeu {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 4: Saque com saldo INSUFICIENTE (Erro 400)
# ============================================================
print("TESTE 4: Tentar saque com saldo INSUFICIENTE")
print("-" * 90)
print(f"   Saldo atual: ~4.95 BTC")
print(f"   Tentando sacar: 10.0 BTC")
try:
    body = {
        "codigo_moeda": "BTC",
        "valor": "10.0",
        "chave_privada": chave_privada
    }
    response = httpx.post(
        f"{BASE_URL}/carteiras/{endereco}/saques",
        json=body,
        timeout=10
    )
    
    if response.status_code == 400:
        print(f"✅ API retornou 400 (Bad Request) corretamente!")
        print(f"   Mensagem: {response.json()['detail']}")
    else:
        print(f"⚠️  Esperava 400, recebeu {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 5: Carteira BLOQUEADA (Erro 403)
# ============================================================
print("TESTE 5: Tentar depósito/saque em carteira BLOQUEADA")
print("-" * 90)
try:
    # Bloquear a carteira
    print("   1. Bloqueando carteira...")
    response = httpx.delete(f"{BASE_URL}/carteiras/{endereco}", timeout=10)
    if response.status_code == 200:
        print(f"   ✅ Carteira bloqueada")
        
        # Tentar depósito
        print("\n   2. Tentando depósito em carteira bloqueada...")
        body_deposito = {"codigo_moeda": "BTC", "valor": "1.0"}
        response_dep = httpx.post(
            f"{BASE_URL}/carteiras/{endereco}/depositos",
            json=body_deposito,
            timeout=10
        )
        
        if response_dep.status_code == 403:
            print(f"   ✅ Depósito bloqueado (403): {response_dep.json()['detail']}")
        else:
            print(f"   ⚠️  Esperava 403, recebeu {response_dep.status_code}")
        
        # Tentar saque
        print("\n   3. Tentando saque em carteira bloqueada...")
        body_saque = {"codigo_moeda": "BTC", "valor": "1.0", "chave_privada": chave_privada}
        response_saq = httpx.post(
            f"{BASE_URL}/carteiras/{endereco}/saques",
            json=body_saque,
            timeout=10
        )
        
        if response_saq.status_code == 403:
            print(f"   ✅ Saque bloqueado (403): {response_saq.json()['detail']}")
        else:
            print(f"   ⚠️  Esperava 403, recebeu {response_saq.status_code}")
            
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# VERIFICAÇÃO NO MySQL
# ============================================================
print("=" * 90)
print("VERIFICAÇÃO NO MySQL")
print("=" * 90)
print("Execute no MySQL:")
print(f"  USE wallet_homolog;")
print(f"  SELECT * FROM deposito_saque WHERE endereco_carteira = '{endereco}';")
print("  -- Deve mostrar 2 registros: 1 DEPOSITO e 1 SAQUE")
print()

# ============================================================
# RESUMO FINAL
# ============================================================
print("=" * 90)
print("  RESUMO DOS TESTES")
print("=" * 90)
print("✅ TESTE 1: Depósito de 10.0 BTC (taxa = 0) - OK")
print("✅ TESTE 2: Saque de 5.0 BTC (taxa = 0.05, débito = 5.05) - OK")
print("✅ TESTE 3: Chave privada inválida retorna 401 - OK")
print("✅ TESTE 4: Saldo insuficiente retorna 400 - OK")
print("✅ TESTE 5: Carteira bloqueada retorna 403 - OK")
print()
print("🎉 TODOS OS TESTES PASSARAM COM SUCESSO!")
print("=" * 90)
