from decimal import Decimal
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class DepositoRequest(BaseModel):
    """
    Request para realizar um depósito em uma carteira.
    """
    codigo_moeda: str = Field(..., description="Código da moeda (BTC, ETH, SOL, USD, BRL)")
    valor: Decimal = Field(..., description="Valor a ser depositado", gt=0)

    @field_validator('valor')
    @classmethod
    def validar_valor_positivo(cls, v):
        if v <= 0:
            raise ValueError("Valor deve ser maior que zero")
        return v

    @field_validator('codigo_moeda')
    @classmethod
    def validar_codigo_moeda(cls, v):
        moedas_validas = ['BTC', 'ETH', 'SOL', 'USD', 'BRL']
        if v.upper() not in moedas_validas:
            raise ValueError(f"Moeda deve ser uma das: {', '.join(moedas_validas)}")
        return v.upper()

    class Config:
        json_encoders = {
            Decimal: lambda v: f"{v:.8f}"
        }


class SaqueRequest(BaseModel):
    """
    Request para realizar um saque de uma carteira.
    Requer validação de chave privada.
    """
    codigo_moeda: str = Field(..., description="Código da moeda (BTC, ETH, SOL, USD, BRL)")
    valor: Decimal = Field(..., description="Valor a ser sacado", gt=0)
    chave_privada: str = Field(..., description="Chave privada da carteira para validação")

    @field_validator('valor')
    @classmethod
    def validar_valor_positivo(cls, v):
        if v <= 0:
            raise ValueError("Valor deve ser maior que zero")
        return v

    @field_validator('codigo_moeda')
    @classmethod
    def validar_codigo_moeda(cls, v):
        moedas_validas = ['BTC', 'ETH', 'SOL', 'USD', 'BRL']
        if v.upper() not in moedas_validas:
            raise ValueError(f"Moeda deve ser uma das: {', '.join(moedas_validas)}")
        return v.upper()

    class Config:
        json_encoders = {
            Decimal: lambda v: f"{v:.8f}"
        }


class TransacaoResponse(BaseModel):
    """
    Resposta de uma operação de depósito ou saque.
    Contém detalhes completos da transação realizada.
    """
    id: int = Field(..., description="ID único da transação")
    endereco_carteira: str = Field(..., description="Endereço da carteira")
    tipo_operacao: Literal["DEPOSITO", "SAQUE"] = Field(..., description="Tipo de operação")
    codigo_moeda: str = Field(..., description="Código da moeda")
    valor: Decimal = Field(..., description="Valor principal da operação")
    taxa: Decimal = Field(..., description="Taxa cobrada (0 para depósito)")
    saldo_anterior: Decimal = Field(..., description="Saldo antes da operação")
    saldo_atual: Decimal = Field(..., description="Saldo após a operação")
    data_hora: datetime = Field(..., description="Data e hora da transação")

    class Config:
        json_encoders = {
            Decimal: lambda v: f"{v:.8f}",
            datetime: lambda v: v.isoformat()
        }
