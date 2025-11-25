from decimal import Decimal
from typing import List
from pydantic import BaseModel, Field


class SaldoMoeda(BaseModel):
    """
    Representa o saldo de uma carteira em uma moeda específica.
    """
    codigo_moeda: str = Field(..., description="Código da moeda (BTC, ETH, SOL, USD, BRL)")
    nome_moeda: str = Field(..., description="Nome completo da moeda")
    saldo: Decimal = Field(default=Decimal("0.00000000"), description="Saldo disponível na moeda")

    class Config:
        json_encoders = {
            Decimal: lambda v: f"{v:.8f}"
        }


class SaldosResponse(BaseModel):
    """
    Resposta contendo todos os saldos de uma carteira em todas as moedas suportadas.
    """
    endereco_carteira: str = Field(..., description="Endereço da carteira")
    saldos: List[SaldoMoeda] = Field(..., description="Lista de saldos por moeda")

    class Config:
        json_encoders = {
            Decimal: lambda v: f"{v:.8f}"
        }
