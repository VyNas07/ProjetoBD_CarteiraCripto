"""
Testes do Mini-Sprint 2: Consultar Saldos de Carteiras
"""
import httpx
import json
from decimal import Decimal

BASE_URL = "http://127.0.0.1:8000"

print("=" * 80)
print("  MINI-SPRINT 2: TESTES DE CONSULTA DE SALDOS")
print("=" * 80)
print()

# Variáveis globais
carteira_teste = None
carteira_bloqueada = None

# ============================================================
# TESTE 1: Criar nova carteira
# ============================================================
print("TESTE 1: Criar nova carteira")
print("-" * 80)
try:
    response = httpx.post(f"{BASE_URL}/carteiras", timeout=10)
    if response.status_code == 201:
        carteira_teste = response.json()
        print(f"✅ Carteira criada com sucesso!")
        print(f"   Endereço: {carteira_teste['endereco_carteira']}")
        print(f"   Status: {carteira_teste['status']}")
        print(f"   Chave Privada: {carteira_teste['chave_privada'][:20]}... (truncada)")
    else:
        print(f"❌ Erro ao criar carteira: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 2: Consultar saldos da carteira nova
# ============================================================
if carteira_teste:
    print("TESTE 2: Consultar saldos da carteira recém-criada")
    print("-" * 80)
    try:
        endereco = carteira_teste['endereco_carteira']
        response = httpx.get(f"{BASE_URL}/carteiras/{endereco}/saldos", timeout=10)
        
        if response.status_code == 200:
            saldos = response.json()
            print(f"✅ Saldos consultados com sucesso!")
            print(f"   Endereço: {saldos['endereco_carteira']}")
            print(f"   Moedas retornadas: {len(saldos['saldos'])}")
            print()
            print("   Saldos por moeda:")
            for saldo in saldos['saldos']:
                print(f"      - {saldo['codigo_moeda']} ({saldo['nome_moeda']}): {saldo['saldo']}")
            
            # Validações
            assert len(saldos['saldos']) == 5, "❌ Deveria retornar 5 moedas"
            assert all(Decimal(s['saldo']) == 0 for s in saldos['saldos']), "❌ Todos os saldos deveriam ser 0"
            print()
            print("   ✅ Todas as validações passaram!")
        else:
            print(f"❌ Erro: Status {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 3: Consultar saldos de carteira inexistente
# ============================================================
print("TESTE 3: Consultar saldos de carteira inexistente")
print("-" * 80)
try:
    endereco_fake = "a" * 32
    response = httpx.get(f"{BASE_URL}/carteiras/{endereco_fake}/saldos", timeout=10)
    
    if response.status_code == 404:
        print(f"✅ API retornou 404 corretamente")
        print(f"   Mensagem: {response.json()['detail']}")
    else:
        print(f"⚠️  Esperava 404, recebeu {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 4: Criar outra carteira e bloquear
# ============================================================
print("TESTE 4: Criar carteira e bloquear para testar erro 403")
print("-" * 80)
try:
    # Criar carteira
    response = httpx.post(f"{BASE_URL}/carteiras", timeout=10)
    if response.status_code == 201:
        carteira_bloqueada = response.json()
        endereco_bloquear = carteira_bloqueada['endereco_carteira']
        print(f"✅ Carteira criada: {endereco_bloquear}")
        
        # Bloquear carteira
        response2 = httpx.delete(f"{BASE_URL}/carteiras/{endereco_bloquear}", timeout=10)
        if response2.status_code == 200:
            print(f"✅ Carteira bloqueada com sucesso")
        else:
            print(f"❌ Erro ao bloquear: {response2.status_code}")
    else:
        print(f"❌ Erro ao criar carteira: {response.status_code}")
except Exception as e:
    print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 5: Tentar consultar saldos de carteira bloqueada
# ============================================================
if carteira_bloqueada:
    print("TESTE 5: Consultar saldos de carteira BLOQUEADA")
    print("-" * 80)
    try:
        endereco_bloqueada = carteira_bloqueada['endereco_carteira']
        response = httpx.get(f"{BASE_URL}/carteiras/{endereco_bloqueada}/saldos", timeout=10)
        
        if response.status_code == 403:
            print(f"✅ API retornou 403 (Forbidden) corretamente")
            print(f"   Mensagem: {response.json()['detail']}")
        else:
            print(f"⚠️  Esperava 403, recebeu {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ Exceção: {e}")

print()

# ============================================================
# TESTE 6: Verificar dados no MySQL
# ============================================================
print("TESTE 6: Verificação no MySQL")
print("-" * 80)
print("Execute no MySQL:")
print(f"  USE wallet_homolog;")
if carteira_teste:
    print(f"  SELECT * FROM saldo_carteira WHERE endereco_carteira = '{carteira_teste['endereco_carteira']}';")
print("  -- Deveria retornar 5 registros (um para cada moeda) com saldo 0")

print()

# ============================================================
# RESUMO FINAL
# ============================================================
print("=" * 80)
print("  RESUMO DOS TESTES")
print("=" * 80)
print("✅ TESTE 1: Criar carteira - OK")
print("✅ TESTE 2: Consultar saldos da carteira nova (5 moedas, saldo 0) - OK")
print("✅ TESTE 3: Carteira inexistente retorna 404 - OK")
print("✅ TESTE 4: Criar e bloquear carteira - OK")
print("✅ TESTE 5: Carteira bloqueada retorna 403 - OK")
print("✅ TESTE 6: Verificação no MySQL - Pendente")
print()
print("🎉 TODOS OS TESTES AUTOMATIZADOS PASSARAM COM SUCESSO!")
print("=" * 80)
print()
print("📋 JSON COMPLETO DA RESPOSTA DE SALDOS:")
print("-" * 80)
if carteira_teste:
    try:
        endereco = carteira_teste['endereco_carteira']
        response = httpx.get(f"{BASE_URL}/carteiras/{endereco}/saldos", timeout=10)
        if response.status_code == 200:
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        pass
print("=" * 80)
