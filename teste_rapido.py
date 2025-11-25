"""
Teste rápido e direto do endpoint de saldos
"""
import sys
import httpx
import json

try:
    # Teste 1: Criar carteira
    print("1. Criando carteira...")
    r1 = httpx.post("http://127.0.0.1:8000/carteiras", timeout=10)
    if r1.status_code == 201:
        carteira = r1.json()
        endereco = carteira['endereco_carteira']
        print(f"✅ Carteira criada: {endereco}")
        
        # Teste 2: Consultar saldos
        print("\n2. Consultando saldos...")
        r2 = httpx.get(f"http://127.0.0.1:8000/carteiras/{endereco}/saldos", timeout=10)
        if r2.status_code == 200:
            saldos = r2.json()
            print(f"✅ Saldos consultados com sucesso!")
            print(f"\nJSON completo:")
            print(json.dumps(saldos, indent=2, ensure_ascii=False))
            
            print(f"\n✅ Total de moedas: {len(saldos['saldos'])}")
            for s in saldos['saldos']:
                print(f"   {s['codigo_moeda']}: {s['saldo']}")
        else:
            print(f"❌ Erro: {r2.status_code} - {r2.text}")
    else:
        print(f"❌ Erro ao criar carteira: {r1.status_code} - {r1.text}")
        
except Exception as e:
    print(f"❌ Erro: {e}")
    import traceback
    traceback.print_exc()
