from fastapi import APIRouter, HTTPException, Depends, status
from decimal import Decimal

from api.services.transacao_service import TransacaoService
from api.persistence.repositories.transacao_repository import TransacaoRepository
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.models.transacao_models import DepositoRequest, SaqueRequest, TransacaoResponse


router = APIRouter(prefix="/carteiras", tags=["Transações"])


def get_transacao_service() -> TransacaoService:
    """
    Dependency injection para o TransacaoService.
    """
    transacao_repo = TransacaoRepository()
    carteira_repo = CarteiraRepository()
    return TransacaoService(transacao_repo, carteira_repo)


@router.post(
    "/{endereco_carteira}/depositos",
    response_model=TransacaoResponse,
    status_code=status.HTTP_201_CREATED
)
def realizar_deposito(
    endereco_carteira: str,
    deposito: DepositoRequest,
    service: TransacaoService = Depends(get_transacao_service),
) -> TransacaoResponse:
    """
    Realiza um depósito em uma carteira.
    
    **Regras:**
    - A carteira deve existir e estar ATIVA
    - Valor deve ser maior que zero
    - Não cobra taxa (valor é creditado integralmente)
    - Atualiza o saldo imediatamente
    
    **Retorna:**
    - Detalhes completos da transação
    - Saldo anterior e atual
    - Taxa = 0.00000000
    
    **Erros:**
    - 404: Carteira não encontrada
    - 403: Carteira está bloqueada
    - 400: Validação de dados (valor inválido, moeda não existe)
    """
    try:
        return service.realizar_deposito(
            endereco_carteira=endereco_carteira,
            codigo_moeda=deposito.codigo_moeda,
            valor=deposito.valor
        )
    except ValueError as e:
        error_msg = str(e)
        
        # Determinar código de erro apropriado
        if "não encontrada" in error_msg:
            raise HTTPException(status_code=404, detail=error_msg)
        elif "bloqueada" in error_msg:
            raise HTTPException(status_code=403, detail=error_msg)
        else:
            raise HTTPException(status_code=400, detail=error_msg)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno ao processar depósito: {str(e)}"
        )


@router.post(
    "/{endereco_carteira}/saques",
    response_model=TransacaoResponse,
    status_code=status.HTTP_201_CREATED
)
def realizar_saque(
    endereco_carteira: str,
    saque: SaqueRequest,
    service: TransacaoService = Depends(get_transacao_service),
) -> TransacaoResponse:
    """
    Realiza um saque de uma carteira.
    
    **Regras:**
    - A carteira deve existir e estar ATIVA
    - Chave privada deve ser válida (validação via hash SHA256)
    - Cobra taxa configurada (1% do valor por padrão)
    - Débito total = valor solicitado + taxa
    - Saldo deve ser suficiente para cobrir débito total
    - Atualiza o saldo imediatamente
    
    **Exemplo:**
    - Saque de 10.0 BTC com taxa de 1%
    - Taxa = 10.0 × 0.01 = 0.1 BTC
    - Débito total = 10.0 + 0.1 = 10.1 BTC
    - Saldo final = saldo_anterior - 10.1 BTC
    
    **Retorna:**
    - Detalhes completos da transação
    - Saldo anterior e atual
    - Taxa cobrada
    
    **Erros:**
    - 404: Carteira não encontrada
    - 403: Carteira está bloqueada
    - 401: Chave privada inválida
    - 400: Saldo insuficiente ou validação de dados
    """
    try:
        return service.realizar_saque(
            endereco_carteira=endereco_carteira,
            codigo_moeda=saque.codigo_moeda,
            valor=saque.valor,
            chave_privada=saque.chave_privada
        )
    except ValueError as e:
        error_msg = str(e)
        
        # Determinar código de erro apropriado
        if "não encontrada" in error_msg:
            raise HTTPException(status_code=404, detail=error_msg)
        elif "bloqueada" in error_msg:
            raise HTTPException(status_code=403, detail=error_msg)
        elif "Chave privada inválida" in error_msg:
            raise HTTPException(status_code=401, detail=error_msg)
        elif "Saldo insuficiente" in error_msg:
            raise HTTPException(status_code=400, detail=error_msg)
        else:
            raise HTTPException(status_code=400, detail=error_msg)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno ao processar saque: {str(e)}"
        )
