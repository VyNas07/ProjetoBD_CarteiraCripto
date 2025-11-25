import os
from decimal import Decimal
from sqlalchemy import text

from api.persistence.repositories.transacao_repository import TransacaoRepository
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.persistence.db import get_connection
from api.models.transacao_models import TransacaoResponse


class TransacaoService:
    """
    Service layer para operações de transações (depósitos e saques).
    Contém a lógica de negócio e validações.
    """

    def __init__(self, transacao_repo: TransacaoRepository, carteira_repo: CarteiraRepository):
        self.transacao_repo = transacao_repo
        self.carteira_repo = carteira_repo

    def realizar_deposito(
        self,
        endereco_carteira: str,
        codigo_moeda: str,
        valor: Decimal
    ) -> TransacaoResponse:
        """
        Realiza um depósito em uma carteira.
        
        Regras de negócio:
        - Carteira deve existir e estar ATIVA
        - Moeda deve existir no sistema
        - Valor deve ser maior que zero
        - Não cobra taxa
        
        Args:
            endereco_carteira: Endereço da carteira
            codigo_moeda: Código da moeda
            valor: Valor a depositar
            
        Returns:
            TransacaoResponse com dados da transação
            
        Raises:
            ValueError: Se validações falharem
        """
        with get_connection() as conn:
            # 1. Validar se carteira existe
            carteira = self.carteira_repo.buscar_por_endereco(endereco_carteira)
            if not carteira:
                raise ValueError(f"Carteira com endereço '{endereco_carteira}' não encontrada")
            
            # 2. Validar se carteira está ATIVA
            if carteira["status"] != "ATIVA":
                raise ValueError(f"Carteira '{endereco_carteira}' está bloqueada e não pode receber depósitos")
            
            # 3. Validar se moeda existe
            query_moeda = text("SELECT COUNT(*) as total FROM moeda WHERE codigo = :codigo")
            result = conn.execute(query_moeda, {"codigo": codigo_moeda})
            if result.scalar() == 0:
                raise ValueError(f"Moeda '{codigo_moeda}' não existe no sistema")
            
            # 4. Validar valor
            if valor <= 0:
                raise ValueError("Valor deve ser maior que zero")
            
            # 5. Registrar depósito
            transacao_data = self.transacao_repo.registrar_deposito(
                conn, endereco_carteira, codigo_moeda, valor
            )
            
            # 6. Retornar resposta
            return TransacaoResponse(**transacao_data)

    def realizar_saque(
        self,
        endereco_carteira: str,
        codigo_moeda: str,
        valor: Decimal,
        chave_privada: str
    ) -> TransacaoResponse:
        """
        Realiza um saque de uma carteira.
        
        Regras de negócio:
        - Carteira deve existir e estar ATIVA
        - Chave privada deve ser válida
        - Moeda deve existir no sistema
        - Valor deve ser maior que zero
        - Cobra taxa configurada (TAXA_SAQUE_PERCENTUAL)
        - Saldo deve ser suficiente para valor + taxa
        
        Args:
            endereco_carteira: Endereço da carteira
            codigo_moeda: Código da moeda
            valor: Valor a sacar
            chave_privada: Chave privada para validação
            
        Returns:
            TransacaoResponse com dados da transação
            
        Raises:
            ValueError: Se validações falharem
        """
        with get_connection() as conn:
            # 1. Validar se carteira existe
            carteira = self.carteira_repo.buscar_por_endereco(endereco_carteira)
            if not carteira:
                raise ValueError(f"Carteira com endereço '{endereco_carteira}' não encontrada")
            
            # 2. Validar se carteira está ATIVA
            if carteira["status"] != "ATIVA":
                raise ValueError(f"Carteira '{endereco_carteira}' está bloqueada e não pode realizar saques")
            
            # 3. Validar chave privada
            if not self.carteira_repo.validar_chave_privada(endereco_carteira, chave_privada):
                raise ValueError("Chave privada inválida")
            
            # 4. Validar se moeda existe
            query_moeda = text("SELECT COUNT(*) as total FROM moeda WHERE codigo = :codigo")
            result = conn.execute(query_moeda, {"codigo": codigo_moeda})
            if result.scalar() == 0:
                raise ValueError(f"Moeda '{codigo_moeda}' não existe no sistema")
            
            # 5. Validar valor
            if valor <= 0:
                raise ValueError("Valor deve ser maior que zero")
            
            # 6. Calcular taxa
            taxa_percentual = Decimal(str(os.getenv("TAXA_SAQUE_PERCENTUAL", "0.01")))
            taxa = valor * taxa_percentual
            
            # 7. Registrar saque (repository valida saldo suficiente)
            transacao_data = self.transacao_repo.registrar_saque(
                conn, endereco_carteira, codigo_moeda, valor, taxa
            )
            
            # 8. Retornar resposta
            return TransacaoResponse(**transacao_data)
