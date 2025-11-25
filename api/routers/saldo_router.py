from fastapi import APIRouter, HTTPException, Depends

from api.services.saldo_service import SaldoService
from api.persistence.repositories.saldo_repository import SaldoRepository
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.models.saldo_models import SaldosResponse


router = APIRouter(prefix="/carteiras", tags=["Saldos"])


def get_saldo_service() -> SaldoService:
    """
    Dependency injection para o SaldoService.
    """
    saldo_repo = SaldoRepository()
    carteira_repo = CarteiraRepository()
    return SaldoService(saldo_repo, carteira_repo)


@router.get("/{endereco_carteira}/saldos", response_model=SaldosResponse, status_code=200)
def consultar_saldos(
    endereco_carteira: str,
    service: SaldoService = Depends(get_saldo_service),
) -> SaldosResponse:
    """
    Consulta os saldos de uma carteira em todas as moedas suportadas.
    
    **Regras:**
    - A carteira deve existir
    - A carteira deve estar ATIVA (não bloqueada)
    - Retorna saldo 0.00000000 para moedas sem movimentação
    
    **Retorna:**
    - Lista com saldos em BTC, ETH, SOL, USD e BRL
    
    **Erros:**
    - 404: Carteira não encontrada
    - 403: Carteira está bloqueada
    """
    try:
        return service.listar_saldos(endereco_carteira)
    except ValueError as e:
        error_msg = str(e)
        
        # Verificar tipo de erro pela mensagem
        if "não encontrada" in error_msg:
            raise HTTPException(status_code=404, detail=error_msg)
        elif "bloqueada" in error_msg:
            raise HTTPException(status_code=403, detail=error_msg)
        else:
            # Erro genérico de validação
            raise HTTPException(status_code=400, detail=error_msg)
    except Exception as e:
        # Erro inesperado
        raise HTTPException(status_code=500, detail=f"Erro interno ao consultar saldos: {str(e)}")
