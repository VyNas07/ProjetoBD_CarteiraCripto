"""
Script simples para testar se a API está funcionando
"""
import sys
sys.path.insert(0, 'C:/Users/vykto/OneDrive/Documentos/GitHub/ProjetoBD_CarteiraCripto/.venv/Lib/site-packages')

import httpx

print("Testando conexão com a API...")
try:
    response = httpx.get("http://127.0.0.1:8000/docs", timeout=5)
    if response.status_code == 200:
        print("✅ API está respondendo!")
        print(f"Status: {response.status_code}")
    else:
        print(f"⚠️ API respondeu com status: {response.status_code}")
except Exception as e:
    print(f"❌ Erro ao conectar: {e}")
    print("\n⚠️ Certifique-se de que a API está rodando em outro terminal:")
    print("   uvicorn api.main:app --reload")
