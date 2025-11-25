-- =========================================================
--  Script de criação da base, usuário,
--  Projeto: Carteira Digital
--  Banco:   MySQL 8+
-- =========================================================

-- 1) Criação da base de homologação
CREATE DATABASE IF NOT EXISTS wallet_homolog DEFAULT CHARACTER SET utf8mb4 DEFAULT COLLATE utf8mb4_0900_ai_ci;

-- 2) Criação do usuário restrito para a API
--    (ajuste a senha conforme necessário)
CREATE USER IF NOT EXISTS 'wallet_api_homolog' @'%' IDENTIFIED BY 'api123';

-- 3) Grants: apenas DML (sem CREATE/DROP/ALTER)
GRANT
SELECT,
INSERT
,
UPDATE,
DELETE ON wallet_homolog.* TO 'wallet_api_homolog' @'%';

FLUSH PRIVILEGES;

-- 4) Usar a base
USE wallet_homolog;

-- =========================================================
--  TABELAS DO SISTEMA
-- =========================================================

-- Tabela: CARTEIRA
-- Armazena as carteiras digitais dos usuários
CREATE TABLE IF NOT EXISTS carteira (
    endereco_carteira CHAR(32) PRIMARY KEY COMMENT 'Endereço único da carteira (chave pública)',
    hash_chave_privada CHAR(64) NOT NULL COMMENT 'Hash SHA256 da chave privada',
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Data de criação da carteira',
    status ENUM('ATIVA', 'BLOQUEADA') DEFAULT 'ATIVA' NOT NULL COMMENT 'Status da carteira',
    INDEX idx_status (status),
    INDEX idx_data_criacao (data_criacao)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'Carteiras digitais de usuários';

-- Tabela: MOEDA
-- Tipos de moedas suportadas pelo sistema (criptomoedas e fiat)
CREATE TABLE IF NOT EXISTS moeda (
    codigo CHAR(3) PRIMARY KEY COMMENT 'Código da moeda (BTC, ETH, USD, etc)',
    nome VARCHAR(50) NOT NULL COMMENT 'Nome completo da moeda',
    tipo ENUM('CRYPTO', 'FIAT') NOT NULL COMMENT 'Tipo da moeda: criptomoeda ou fiat',
    INDEX idx_tipo (tipo)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'Moedas suportadas pelo sistema';

-- Tabela: SALDO_CARTEIRA
-- Saldos de cada carteira por moeda
CREATE TABLE IF NOT EXISTS saldo_carteira (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    endereco_carteira CHAR(32) NOT NULL COMMENT 'Endereço da carteira',
    codigo_moeda CHAR(3) NOT NULL COMMENT 'Código da moeda',
    saldo DECIMAL(20, 8) DEFAULT 0.00000000 NOT NULL COMMENT 'Saldo disponível',
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Última atualização do saldo',
    CONSTRAINT fk_saldo_carteira FOREIGN KEY (endereco_carteira) REFERENCES carteira (endereco_carteira) ON DELETE CASCADE,
    CONSTRAINT fk_saldo_moeda FOREIGN KEY (codigo_moeda) REFERENCES moeda (codigo) ON DELETE RESTRICT,
    CONSTRAINT chk_saldo_positivo CHECK (saldo >= 0),
    UNIQUE KEY uk_carteira_moeda (
        endereco_carteira,
        codigo_moeda
    ),
    INDEX idx_endereco_carteira (endereco_carteira),
    INDEX idx_codigo_moeda (codigo_moeda)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'Saldos das carteiras por moeda';

-- Tabela: DEPOSITO_SAQUE
-- Registra operações de depósito e saque
CREATE TABLE IF NOT EXISTS deposito_saque (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    endereco_carteira CHAR(32) NOT NULL COMMENT 'Endereço da carteira',
    codigo_moeda CHAR(3) NOT NULL COMMENT 'Código da moeda',
    tipo_operacao ENUM('DEPOSITO', 'SAQUE') NOT NULL COMMENT 'Tipo de operação',
    valor DECIMAL(20, 8) NOT NULL COMMENT 'Valor da operação',
    taxa DECIMAL(20, 8) DEFAULT 0.00000000 COMMENT 'Taxa cobrada na operação',
    data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Data e hora da operação',
    CONSTRAINT fk_depsaq_carteira FOREIGN KEY (endereco_carteira) REFERENCES carteira (endereco_carteira) ON DELETE CASCADE,
    CONSTRAINT fk_depsaq_moeda FOREIGN KEY (codigo_moeda) REFERENCES moeda (codigo) ON DELETE RESTRICT,
    CONSTRAINT chk_valor_positivo CHECK (valor > 0),
    CONSTRAINT chk_taxa_nao_negativa CHECK (taxa >= 0),
    INDEX idx_endereco_carteira_ds (endereco_carteira),
    INDEX idx_tipo_operacao (tipo_operacao),
    INDEX idx_data_hora_ds (data_hora)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'Histórico de depósitos e saques';

-- Tabela: CONVERSAO
-- Registra conversões entre moedas
CREATE TABLE IF NOT EXISTS conversao (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    endereco_carteira CHAR(32) NOT NULL COMMENT 'Endereço da carteira',
    moeda_origem CHAR(3) NOT NULL COMMENT 'Moeda de origem',
    moeda_destino CHAR(3) NOT NULL COMMENT 'Moeda de destino',
    valor_origem DECIMAL(20, 8) NOT NULL COMMENT 'Valor na moeda de origem',
    valor_destino DECIMAL(20, 8) NOT NULL COMMENT 'Valor na moeda de destino',
    cotacao DECIMAL(20, 8) NOT NULL COMMENT 'Cotação utilizada na conversão',
    taxa DECIMAL(20, 8) DEFAULT 0.00000000 COMMENT 'Taxa cobrada na conversão',
    data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Data e hora da conversão',
    CONSTRAINT fk_conv_carteira FOREIGN KEY (endereco_carteira) REFERENCES carteira (endereco_carteira) ON DELETE CASCADE,
    CONSTRAINT fk_conv_moeda_origem FOREIGN KEY (moeda_origem) REFERENCES moeda (codigo) ON DELETE RESTRICT,
    CONSTRAINT fk_conv_moeda_destino FOREIGN KEY (moeda_destino) REFERENCES moeda (codigo) ON DELETE RESTRICT,
    CONSTRAINT chk_valor_origem_positivo CHECK (valor_origem > 0),
    CONSTRAINT chk_valor_destino_positivo CHECK (valor_destino > 0),
    CONSTRAINT chk_cotacao_positiva CHECK (cotacao > 0),
    CONSTRAINT chk_taxa_conv_nao_negativa CHECK (taxa >= 0),
    INDEX idx_endereco_carteira_conv (endereco_carteira),
    INDEX idx_moeda_origem (moeda_origem),
    INDEX idx_moeda_destino (moeda_destino),
    INDEX idx_data_hora_conv (data_hora)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'Histórico de conversões entre moedas';

-- Tabela: TRANSFERENCIA
-- Registra transferências entre carteiras
CREATE TABLE IF NOT EXISTS transferencia (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    endereco_origem CHAR(32) NOT NULL COMMENT 'Endereço da carteira de origem',
    endereco_destino CHAR(32) NOT NULL COMMENT 'Endereço da carteira de destino',
    codigo_moeda CHAR(3) NOT NULL COMMENT 'Código da moeda transferida',
    valor DECIMAL(20, 8) NOT NULL COMMENT 'Valor transferido',
    taxa DECIMAL(20, 8) DEFAULT 0.00000000 COMMENT 'Taxa cobrada na transferência',
    data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Data e hora da transferência',
    CONSTRAINT fk_transf_origem FOREIGN KEY (endereco_origem) REFERENCES carteira (endereco_carteira) ON DELETE CASCADE,
    CONSTRAINT fk_transf_destino FOREIGN KEY (endereco_destino) REFERENCES carteira (endereco_carteira) ON DELETE CASCADE,
    CONSTRAINT fk_transf_moeda FOREIGN KEY (codigo_moeda) REFERENCES moeda (codigo) ON DELETE RESTRICT,
    CONSTRAINT chk_valor_transf_positivo CHECK (valor > 0),
    CONSTRAINT chk_taxa_transf_nao_negativa CHECK (taxa >= 0),
    CONSTRAINT chk_carteiras_diferentes CHECK (
        endereco_origem != endereco_destino
    ),
    INDEX idx_endereco_origem (endereco_origem),
    INDEX idx_endereco_destino (endereco_destino),
    INDEX idx_codigo_moeda_transf (codigo_moeda),
    INDEX idx_data_hora_transf (data_hora)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'Histórico de transferências entre carteiras';

-- =========================================================
--  POPULAÇÃO INICIAL DE DADOS
-- =========================================================

-- Inserir moedas suportadas pelo sistema
INSERT INTO
    moeda (codigo, nome, tipo)
VALUES ('BTC', 'Bitcoin', 'CRYPTO'),
    ('ETH', 'Ethereum', 'CRYPTO'),
    ('SOL', 'Solana', 'CRYPTO'),
    (
        'USD',
        'Dólar Americano',
        'FIAT'
    ),
    (
        'BRL',
        'Real Brasileiro',
        'FIAT'
    )
ON DUPLICATE KEY UPDATE
    nome = VALUES(nome),
    tipo = VALUES(tipo);

-- =========================================================
--  FIM DO SCRIPT
-- =========================================================