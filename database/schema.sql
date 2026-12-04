
-- =====================================================================
-- Sistema de Controle de Estoque e Fiado
-- Banco de dados MySQL 8
-- =====================================================================

CREATE DATABASE IF NOT EXISTS mercado
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE mercado;

-- ---------------------------------------------------------------------
-- PRODUTOS
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS produtos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_barras VARCHAR(20) NULL UNIQUE,
    nome VARCHAR(100) NOT NULL UNIQUE,
    marca VARCHAR(100) NULL,
    foto VARCHAR(255) NULL,
    preco DECIMAL(10,2) NOT NULL CHECK (preco >= 0),
    estoque DECIMAL(12,3) NOT NULL DEFAULT 0 CHECK (estoque >= 0),
    estoque_minimo DECIMAL(12,3) NOT NULL DEFAULT 0 CHECK (estoque_minimo >= 0),
    unidade_medida VARCHAR(5) NOT NULL DEFAULT 'UN',
    custo DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (custo >= 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- CLIENTES E CONTAS
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS clientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    telefone VARCHAR(20),
    limite_fiado DECIMAL(10,2) NOT NULL DEFAULT 0
        CHECK (limite_fiado >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS contas (
    cliente_id INT PRIMARY KEY,
    saldo_devedor DECIMAL(10,2) NOT NULL DEFAULT 0
        CHECK (saldo_devedor >= 0),
    FOREIGN KEY (cliente_id)
        REFERENCES clientes(id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- DISTRIBUIDORAS
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS distribuidoras (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    cnpj VARCHAR(20) NULL UNIQUE,
    telefone VARCHAR(20) NULL,
    email VARCHAR(120) NULL,
    endereco VARCHAR(255) NULL,
    observacoes TEXT NULL,
    ativo BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- COMPRAS
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS compras (
    id INT AUTO_INCREMENT PRIMARY KEY,
    distribuidora_id INT NULL,
    numero_nota VARCHAR(50) NULL,
    data_compra DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    observacoes TEXT NULL,
    total DECIMAL(10,2) NOT NULL DEFAULT 0,

  FOREIGN KEY (distribuidora_id)
      REFERENCES distribuidoras(id)
      ON DELETE SET NULL
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- ITENS DE COMPRA
-- Cada item representa um lote recebido.
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS itens_compra (
    id INT AUTO_INCREMENT PRIMARY KEY,
    compra_id INT NOT NULL,
    produto_id INT NOT NULL,
    codigo_lote VARCHAR(80) NULL,
    quantidade DECIMAL(12,3) NOT NULL CHECK (quantidade > 0),
    quantidade_disponivel DECIMAL(12,3) NOT NULL,
    custo_unitario DECIMAL(10,2) NOT NULL CHECK (custo_unitario >= 0),
    validade DATE NULL,
    subtotal DECIMAL(10,2) NOT NULL,

    FOREIGN KEY (compra_id)
        REFERENCES compras(id)
        ON DELETE CASCADE,

    FOREIGN KEY (produto_id)
        REFERENCES produtos(id),

    CHECK (quantidade_disponivel >= 0),
    CHECK (quantidade_disponivel <= quantidade)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- VENDAS
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS vendas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT NULL,
    data_hora DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    forma_pagamento ENUM(
        'dinheiro',
        'cartao',
        'pix',
        'fiado'
    ) NOT NULL DEFAULT 'dinheiro',

    total DECIMAL(10,2) NOT NULL DEFAULT 0,

    FOREIGN KEY (cliente_id)
        REFERENCES clientes(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS itens_venda (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venda_id INT NOT NULL,
    produto_id INT NOT NULL,
    quantidade DECIMAL(12,3) NOT NULL CHECK (quantidade > 0),
    preco_unit DECIMAL(10,2) NOT NULL,
    custo_unit DECIMAL(10,2) NOT NULL DEFAULT 0,

    FOREIGN KEY (venda_id)
        REFERENCES vendas(id)
        ON DELETE CASCADE,

    FOREIGN KEY (produto_id)
        REFERENCES produtos(id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- PAGAMENTOS DE DÍVIDAS
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS pagamentos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT NOT NULL,
    data_hora DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    valor DECIMAL(10,2) NOT NULL CHECK (valor > 0),

    forma_pagamento ENUM(
        'dinheiro',
        'cartao',
        'pix'
    ) NOT NULL DEFAULT 'dinheiro',

    FOREIGN KEY (cliente_id)
        REFERENCES clientes(id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- PROMOÇÕES
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS promocoes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    produto_id INT NOT NULL,
    preco_promocional DECIMAL(10,2) NOT NULL
        CHECK (preco_promocional >= 0),
    data_inicio DATETIME NOT NULL,
    data_fim DATETIME NOT NULL,
    ativo BOOLEAN NOT NULL DEFAULT TRUE,

    FOREIGN KEY (produto_id)
        REFERENCES produtos(id)
        ON DELETE CASCADE,

    CHECK (data_fim > data_inicio)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- ÍNDICES
-- ---------------------------------------------------------------------

CREATE INDEX idx_vendas_data
    ON vendas (data_hora);

CREATE INDEX idx_vendas_cli
    ON vendas (cliente_id);

CREATE INDEX idx_itens_venda
    ON itens_venda (venda_id);

CREATE INDEX idx_itens_produto
    ON itens_venda (produto_id);

CREATE INDEX idx_pagamentos_cl
    ON pagamentos (cliente_id);

CREATE INDEX idx_compras_data
    ON compras (data_compra);

CREATE INDEX idx_compras_distribuidora
    ON compras (distribuidora_id);

CREATE INDEX idx_itens_compra_produto
    ON itens_compra (produto_id);

CREATE INDEX idx_itens_compra_validade
    ON itens_compra (validade);

CREATE INDEX idx_promocoes_periodo
    ON promocoes (produto_id, data_inicio, data_fim);

-- ---------------------------------------------------------------------
-- GATILHOS
-- ---------------------------------------------------------------------

DROP TRIGGER IF EXISTS trg_cliente_cria_conta;
DROP TRIGGER IF EXISTS trg_venda_valida;
DROP TRIGGER IF EXISTS trg_item_antes;
DROP TRIGGER IF EXISTS trg_item_depois;
DROP TRIGGER IF EXISTS trg_pagamento_antes;
DROP TRIGGER IF EXISTS trg_pagamento_depois;

DELIMITER $$

-- Todo cliente novo ganha uma conta zerada.

CREATE TRIGGER trg_cliente_cria_conta
AFTER INSERT ON clientes
FOR EACH ROW
BEGIN
    INSERT INTO contas (cliente_id, saldo_devedor)
    VALUES (NEW.id, 0);
END$$

-- Venda no fiado precisa de cliente.

CREATE TRIGGER trg_venda_valida
BEFORE INSERT ON vendas
FOR EACH ROW
BEGIN
    IF NEW.forma_pagamento = 'fiado'
       AND NEW.cliente_id IS NULL THEN

        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Venda no fiado exige um cliente.';
    END IF;
END$$

-- Confere se existe estoque suficiente.

CREATE TRIGGER trg_item_antes
BEFORE INSERT ON itens_venda
FOR EACH ROW
BEGIN
    DECLARE v_estoque DECIMAL(12,3);

    SELECT estoque
    INTO v_estoque
    FROM produtos
    WHERE id = NEW.produto_id;

    IF v_estoque IS NULL OR v_estoque < NEW.quantidade THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'Estoque insuficiente para o produto vendido.';
    END IF;
END$$

-- Atualiza estoque, total da venda e dívida do cliente.

CREATE TRIGGER trg_item_depois
AFTER INSERT ON itens_venda
FOR EACH ROW
BEGIN
    DECLARE v_forma VARCHAR(20);
    DECLARE v_cliente INT;

    UPDATE produtos
    SET estoque = estoque - NEW.quantidade
    WHERE id = NEW.produto_id;

    UPDATE vendas
    SET total = total + (NEW.quantidade * NEW.preco_unit)
    WHERE id = NEW.venda_id;

    SELECT forma_pagamento, cliente_id
    INTO v_forma, v_cliente
    FROM vendas
    WHERE id = NEW.venda_id;

    IF v_forma = 'fiado' THEN
        UPDATE contas
        SET saldo_devedor = saldo_devedor +
            (NEW.quantidade * NEW.preco_unit)
        WHERE cliente_id = v_cliente;
    END IF;
END$$

-- Pagamento não pode ultrapassar a dívida.

CREATE TRIGGER trg_pagamento_antes
BEFORE INSERT ON pagamentos
FOR EACH ROW
BEGIN
    DECLARE v_saldo DECIMAL(10,2);

    SELECT saldo_devedor
    INTO v_saldo
    FROM contas
    WHERE cliente_id = NEW.cliente_id;

    IF v_saldo IS NULL OR NEW.valor > v_saldo THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
            'O pagamento é maior que o valor devido pelo cliente.';
    END IF;
END$$

-- Abate o pagamento da dívida.

CREATE TRIGGER trg_pagamento_depois
AFTER INSERT ON pagamentos
FOR EACH ROW
BEGIN
    UPDATE contas
    SET saldo_devedor = saldo_devedor - NEW.valor
    WHERE cliente_id = NEW.cliente_id;
END$$

DELIMITER ;
