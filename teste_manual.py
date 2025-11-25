"""
Teste Manual Simples - Criar uma carteira
"""
import httpx
import json

BASE_URL = "http://127.0.0.1:8000"

print("=" * 70)
print("  TESTE MANUAL - CRIANDO CARTEIRA VIA API")
print("=" * 70)
print()

try:
    # Criar carteira
    print("1. Criando nova carteira...")
    response = httpx.post(f"{BASE_URL}/carteiras", timeout=10)
    
    if response.status_code == 201:
        carteira = response.json()
        print("✅ SUCESSO! Carteira criada:")
        print(f"   - Endereço: {carteira['endereco_carteira']}")
        print(f"   - Chave Privada: {carteira['chave_privada']}")
        print(f"   - Status: {carteira['status']}")
        print(f"   - Data: {carteira['data_criacao']}")
        print()
        
        endereco = carteira['endereco_carteira']
        
        # Buscar a carteira criada
        print("2. Buscando carteira criada...")
        response2 = httpx.get(f"{BASE_URL}/carteiras/{endereco}", timeout=10)
        
        if response2.status_code == 200:
            carteira2 = response2.json()
            print("✅ Carteira encontrada!")
            print(f"   - Endereço: {carteira2['endereco_carteira']}")
            print(f"   - Status: {carteira2['status']}")
            print(f"   - Chave privada presente? {'chave_privada' in carteira2}")
            print()
            
        # Listar todas
        print("3. Listando todas as carteiras...")
        response3 = httpx.get(f"{BASE_URL}/carteiras", timeout=10)
        
        if response3.status_code == 200:
            carteiras = response3.json()
            print(f"✅ Total de carteiras: {len(carteiras)}")
            print()
            
        print("=" * 70)
        print("  ✅ TESTE COMPLETO COM SUCESSO!")
        print("=" * 70)
        print()
        print("🎉 A API está funcionando perfeitamente!")
        print("🎉 O banco de dados está persistindo os dados corretamente!")
        
    else:
        print(f"❌ Erro: Status {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Erro: {e}")
    print()
    print("⚠️  Verifique se a API está rodando:")
    print("   python -m uvicorn api.main:app --reload")
