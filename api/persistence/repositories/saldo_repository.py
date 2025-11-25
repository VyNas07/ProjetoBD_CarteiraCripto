from decimal import Decimal
from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.engine import Connection


class SaldoRepository:
    """
    Repository para operações relacionadas a saldos de carteiras.
    Usa SQL puro sem ORM.
    """

    def buscar_saldos_por_carteira(self, conn: Connection, endereco_carteira: str) -> List[Dict[str, Any]]:
        """
        Busca os saldos de uma carteira em todas as moedas suportadas.
        Retorna saldo 0 para moedas que não têm registro na tabela SALDO_CARTEIRA.
        
        Args:
            conn: Conexão ativa do SQLAlchemy
            endereco_carteira: Endereço da carteira
            
        Returns:
            Lista de dicts com codigo_moeda, nome_moeda e saldo
        """
        query = text("""
            SELECT 
                m.codigo as codigo_moeda,
                m.nome as nome_moeda,
                COALESCE(sc.saldo, 0) as saldo
            FROM moeda m
            LEFT JOIN saldo_carteira sc 
                ON m.codigo = sc.codigo_moeda 
                AND sc.endereco_carteira = :endereco
            ORDER BY m.codigo
        """)
        
        result = conn.execute(query, {"endereco": endereco_carteira})
        rows = result.mappings().all()
        
        # Converter para lista de dicts e garantir que saldo seja Decimal
        saldos = []
        for row in rows:
            saldos.append({
                "codigo_moeda": row["codigo_moeda"],
                "nome_moeda": row["nome_moeda"],
                "saldo": Decimal(str(row["saldo"]))
            })
        
        return saldos

    def inicializar_saldos_carteira(self, conn: Connection, endereco_carteira: str) -> None:
        """
        Inicializa os saldos de uma carteira recém-criada.
        Insere um registro com saldo 0 para cada moeda suportada.
        Usa INSERT IGNORE para evitar erro caso o registro já exista.
        
        Args:
            conn: Conexão ativa do SQLAlchemy
            endereco_carteira: Endereço da carteira
        """
        query = text("""
            INSERT INTO saldo_carteira (endereco_carteira, codigo_moeda, saldo)
            SELECT :endereco, codigo, 0.00000000
            FROM moeda
            ON DUPLICATE KEY UPDATE saldo = saldo
        """)
        
        conn.execute(query, {"endereco": endereco_carteira})

    def obter_saldo_moeda(self, conn: Connection, endereco_carteira: str, codigo_moeda: str) -> Decimal:
        """
        Obtém o saldo de uma carteira em uma moeda específica.
        Retorna 0 se não houver registro.
        
        Args:
            conn: Conexão ativa do SQLAlchemy
            endereco_carteira: Endereço da carteira
            codigo_moeda: Código da moeda (BTC, ETH, etc)
            
        Returns:
            Saldo como Decimal
        """
        query = text("""
            SELECT COALESCE(saldo, 0) as saldo
            FROM saldo_carteira
            WHERE endereco_carteira = :endereco 
              AND codigo_moeda = :moeda
        """)
        
        result = conn.execute(query, {"endereco": endereco_carteira, "moeda": codigo_moeda})
        row = result.mappings().first()
        
        if row:
            return Decimal(str(row["saldo"]))
        return Decimal("0.00000000")

    def atualizar_saldo(
        self, 
        conn: Connection, 
        endereco_carteira: str, 
        codigo_moeda: str, 
        novo_saldo: Decimal
    ) -> None:
        """
        Atualiza o saldo de uma carteira em uma moeda específica.
        Se não existir registro, cria um novo.
        
        Args:
            conn: Conexão ativa do SQLAlchemy
            endereco_carteira: Endereço da carteira
            codigo_moeda: Código da moeda
            novo_saldo: Novo valor do saldo
        """
        query = text("""
            INSERT INTO saldo_carteira (endereco_carteira, codigo_moeda, saldo)
            VALUES (:endereco, :moeda, :saldo)
            ON DUPLICATE KEY UPDATE saldo = :saldo
        """)
        
        conn.execute(query, {
            "endereco": endereco_carteira,
            "moeda": codigo_moeda,
            "saldo": novo_saldo
        })
