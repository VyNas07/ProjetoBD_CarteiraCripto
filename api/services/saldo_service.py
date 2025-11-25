from api.persistence.repositories.saldo_repository import SaldoRepository
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.persistence.db import get_connection
from api.models.saldo_models import SaldosResponse, SaldoMoeda


class SaldoService:
    """
    Service layer para operações relacionadas a saldos de carteiras.
    Contém a lógica de negócio e validações.
    """

    def __init__(self, saldo_repo: SaldoRepository, carteira_repo: CarteiraRepository):
        self.saldo_repo = saldo_repo
        self.carteira_repo = carteira_repo

    def listar_saldos(self, endereco_carteira: str) -> SaldosResponse:
        """
        Lista os saldos de uma carteira em todas as moedas suportadas.
        
        Regras de negócio:
        - A carteira deve existir
        - A carteira deve estar ATIVA (não bloqueada)
        - Retorna saldo 0 para moedas sem registro
        
        Args:
            endereco_carteira: Endereço da carteira
            
        Returns:
            SaldosResponse com lista de saldos por moeda
            
        Raises:
            ValueError: Se carteira não existir ou estiver bloqueada
        """
        with get_connection() as conn:
            # 1. Validar se a carteira existe
            carteira = self.carteira_repo.buscar_por_endereco(endereco_carteira)
            if not carteira:
                raise ValueError(f"Carteira com endereço '{endereco_carteira}' não encontrada")
            
            # 2. Validar se a carteira está ATIVA
            if carteira["status"] == "BLOQUEADA":
                raise ValueError(f"Carteira '{endereco_carteira}' está bloqueada e não pode ser consultada")
            
            # 3. Buscar saldos
            saldos_data = self.saldo_repo.buscar_saldos_por_carteira(conn, endereco_carteira)
            
            # 4. Converter para objetos Pydantic
            saldos_moedas = [
                SaldoMoeda(
                    codigo_moeda=saldo["codigo_moeda"],
                    nome_moeda=saldo["nome_moeda"],
                    saldo=saldo["saldo"]
                )
                for saldo in saldos_data
            ]
            
            return SaldosResponse(
                endereco_carteira=endereco_carteira,
                saldos=saldos_moedas
            )
