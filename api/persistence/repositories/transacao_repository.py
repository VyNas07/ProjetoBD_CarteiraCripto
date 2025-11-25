from decimal import Decimal
from typing import Dict, Any
from sqlalchemy import text
from sqlalchemy.engine import Connection

from api.persistence.repositories.saldo_repository import SaldoRepository


class TransacaoRepository:
    """
    Repository para operações de transações (depósitos e saques).
    Usa SQL puro sem ORM.
    """

    def __init__(self):
        self.saldo_repo = SaldoRepository()

    def registrar_deposito(
        self,
        conn: Connection,
        endereco_carteira: str,
        codigo_moeda: str,
        valor: Decimal
    ) -> Dict[str, Any]:
        """
        Registra um depósito na carteira.
        Atualiza o saldo e insere registro na tabela DEPOSITO_SAQUE.
        
        Args:
            conn: Conexão ativa (já em transação)
            endereco_carteira: Endereço da carteira
            codigo_moeda: Código da moeda
            valor: Valor a ser depositado
            
        Returns:
            Dict com dados da transação: id, saldo_anterior, saldo_atual, etc.
        """
        # 1. Buscar saldo atual
        saldo_anterior = self.saldo_repo.obter_saldo_moeda(conn, endereco_carteira, codigo_moeda)
        
        # 2. Calcular novo saldo (depósito não tem taxa)
        saldo_atual = saldo_anterior + valor
        taxa = Decimal("0.00000000")
        
        # 3. Atualizar saldo
        self.saldo_repo.atualizar_saldo(conn, endereco_carteira, codigo_moeda, saldo_atual)
        
        # 4. Inserir registro na tabela DEPOSITO_SAQUE
        query_insert = text("""
            INSERT INTO deposito_saque 
                (endereco_carteira, codigo_moeda, tipo_operacao, valor, taxa, data_hora)
            VALUES 
                (:endereco, :moeda, 'DEPOSITO', :valor, :taxa, NOW())
        """)
        
        result = conn.execute(query_insert, {
            "endereco": endereco_carteira,
            "moeda": codigo_moeda,
            "valor": valor,
            "taxa": taxa
        })
        
        # 5. Obter ID da transação inserida
        transacao_id = result.lastrowid
        
        # 6. Buscar dados completos da transação
        query_select = text("""
            SELECT id, endereco_carteira, codigo_moeda, tipo_operacao, 
                   valor, taxa, data_hora
            FROM deposito_saque
            WHERE id = :id
        """)
        
        row = conn.execute(query_select, {"id": transacao_id}).mappings().first()
        
        # 7. Retornar dados da transação
        return {
            "id": row["id"],
            "endereco_carteira": row["endereco_carteira"],
            "tipo_operacao": row["tipo_operacao"],
            "codigo_moeda": row["codigo_moeda"],
            "valor": Decimal(str(row["valor"])),
            "taxa": Decimal(str(row["taxa"])),
            "saldo_anterior": saldo_anterior,
            "saldo_atual": saldo_atual,
            "data_hora": row["data_hora"]
        }

    def registrar_saque(
        self,
        conn: Connection,
        endereco_carteira: str,
        codigo_moeda: str,
        valor: Decimal,
        taxa: Decimal
    ) -> Dict[str, Any]:
        """
        Registra um saque da carteira.
        Valida saldo suficiente, atualiza saldo e insere registro.
        
        Args:
            conn: Conexão ativa (já em transação)
            endereco_carteira: Endereço da carteira
            codigo_moeda: Código da moeda
            valor: Valor a ser sacado
            taxa: Taxa a ser cobrada
            
        Returns:
            Dict com dados da transação
            
        Raises:
            ValueError: Se saldo insuficiente
        """
        # 1. Buscar saldo atual
        saldo_anterior = self.saldo_repo.obter_saldo_moeda(conn, endereco_carteira, codigo_moeda)
        
        # 2. Calcular débito total (valor + taxa)
        debito_total = valor + taxa
        
        # 3. Validar saldo suficiente
        if saldo_anterior < debito_total:
            raise ValueError(
                f"Saldo insuficiente. Disponível: {saldo_anterior:.8f} {codigo_moeda}. "
                f"Necessário: {debito_total:.8f} {codigo_moeda} (valor: {valor:.8f} + taxa: {taxa:.8f})"
            )
        
        # 4. Calcular novo saldo
        saldo_atual = saldo_anterior - debito_total
        
        # 5. Atualizar saldo
        self.saldo_repo.atualizar_saldo(conn, endereco_carteira, codigo_moeda, saldo_atual)
        
        # 6. Inserir registro na tabela DEPOSITO_SAQUE
        query_insert = text("""
            INSERT INTO deposito_saque 
                (endereco_carteira, codigo_moeda, tipo_operacao, valor, taxa, data_hora)
            VALUES 
                (:endereco, :moeda, 'SAQUE', :valor, :taxa, NOW())
        """)
        
        result = conn.execute(query_insert, {
            "endereco": endereco_carteira,
            "moeda": codigo_moeda,
            "valor": valor,
            "taxa": taxa
        })
        
        # 7. Obter ID da transação inserida
        transacao_id = result.lastrowid
        
        # 8. Buscar dados completos da transação
        query_select = text("""
            SELECT id, endereco_carteira, codigo_moeda, tipo_operacao, 
                   valor, taxa, data_hora
            FROM deposito_saque
            WHERE id = :id
        """)
        
        row = conn.execute(query_select, {"id": transacao_id}).mappings().first()
        
        # 9. Retornar dados da transação
        return {
            "id": row["id"],
            "endereco_carteira": row["endereco_carteira"],
            "tipo_operacao": row["tipo_operacao"],
            "codigo_moeda": row["codigo_moeda"],
            "valor": Decimal(str(row["valor"])),
            "taxa": Decimal(str(row["taxa"])),
            "saldo_anterior": saldo_anterior,
            "saldo_atual": saldo_atual,
            "data_hora": row["data_hora"]
        }
