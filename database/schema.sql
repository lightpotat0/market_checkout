-- =====================================================================
-- Sistema de Controle de Estoque e Fiado - Banco de dados MySQL 8
-- Para criar:  mysql -u root -p < schema.sql
-- =====================================================================

CREATE DATABASE IF NOT EXISTS mercado
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mercado;

-- ---------------------------------------------------------------------
-- Tabelas (modelo normalizado até a 3FN)
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS produtos (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  codigo_barras  VARCHAR(20)   NULL UNIQUE,   -- EAN/GTIN lido pelo leitor
  nome           VARCHAR(100)  NOT NULL UNIQUE,
  marca          VARCHAR(100)  NULL,
  foto           VARCHAR(255)  NULL,          -- nome do arquivo na pasta fotos/
  preco          DECIMAL(10,2) NOT NULL CHECK (preco >= 0),
  estoque        INT           NOT NULL DEFAULT 0 CHECK (estoque >= 0),
  estoque_minimo INT           NOT NULL DEFAULT 0 CHECK (estoque_minimo >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS clientes (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  nome         VARCHAR(100)  NOT NULL,
  telefone     VARCHAR(20),
  limite_fiado DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (limite_fiado >= 0)
) ENGINE=InnoDB;

-- Uma conta por cliente: guarda quanto ele está devendo.
CREATE TABLE IF NOT EXISTS contas (
  cliente_id    INT PRIMARY KEY,
  saldo_devedor DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (saldo_devedor >= 0),
  FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS vendas (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  cliente_id      INT NULL,
  data_hora       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  forma_pagamento ENUM('avista','fiado') NOT NULL,
  total           DECIMAL(10,2) NOT NULL DEFAULT 0,
  FOREIGN KEY (cliente_id) REFERENCES clientes(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS itens_venda (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  venda_id   INT NOT NULL,
  produto_id INT NOT NULL,
  quantidade INT NOT NULL CHECK (quantidade > 0),
  preco_unit DECIMAL(10,2) NOT NULL,  -- preço do dia da venda
  FOREIGN KEY (venda_id)   REFERENCES vendas(id) ON DELETE CASCADE,
  FOREIGN KEY (produto_id) REFERENCES produtos(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pagamentos (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  cliente_id INT NOT NULL,
  data_hora  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  valor      DECIMAL(10,2) NOT NULL CHECK (valor > 0),
  FOREIGN KEY (cliente_id) REFERENCES clientes(id)
) ENGINE=InnoDB;

CREATE INDEX idx_vendas_data   ON vendas (data_hora);
CREATE INDEX idx_vendas_cli    ON vendas (cliente_id);
CREATE INDEX idx_itens_venda   ON itens_venda (venda_id);
CREATE INDEX idx_pagamentos_cl ON pagamentos (cliente_id);

-- ---------------------------------------------------------------------
-- Gatilhos (regras automáticas do sistema)
-- ---------------------------------------------------------------------

DROP TRIGGER IF EXISTS trg_cliente_cria_conta;
DROP TRIGGER IF EXISTS trg_venda_valida;
DROP TRIGGER IF EXISTS trg_item_antes;
DROP TRIGGER IF EXISTS trg_item_depois;
DROP TRIGGER IF EXISTS trg_pagamento_antes;
DROP TRIGGER IF EXISTS trg_pagamento_depois;

DELIMITER $$

-- Todo cliente novo ganha uma conta zerada.
CREATE TRIGGER trg_cliente_cria_conta AFTER INSERT ON clientes
FOR EACH ROW
BEGIN
  INSERT INTO contas (cliente_id, saldo_devedor) VALUES (NEW.id, 0);
END$$

-- Venda no fiado precisa de cliente.
CREATE TRIGGER trg_venda_valida BEFORE INSERT ON vendas
FOR EACH ROW
BEGIN
  IF NEW.forma_pagamento = 'fiado' AND NEW.cliente_id IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Venda no fiado exige um cliente.';
  END IF;
END$$

-- Antes de gravar o item: confere estoque e limite do fiado.
CREATE TRIGGER trg_item_antes BEFORE INSERT ON itens_venda
FOR EACH ROW
BEGIN
  DECLARE v_estoque INT;
  DECLARE v_nome    VARCHAR(100);
  DECLARE v_forma   VARCHAR(10);
  DECLARE v_cliente INT;
  DECLARE v_saldo   DECIMAL(10,2);
  DECLARE v_limite  DECIMAL(10,2);

  SELECT estoque, nome INTO v_estoque, v_nome
    FROM produtos WHERE id = NEW.produto_id;

  IF v_estoque < NEW.quantidade THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = CONCAT('Estoque insuficiente para "', v_nome,
                                '". Disponível: ', v_estoque, '.');
  END IF;

  SELECT forma_pagamento, cliente_id INTO v_forma, v_cliente
    FROM vendas WHERE id = NEW.venda_id;

  IF v_forma = 'fiado' THEN
    SELECT c.saldo_devedor, cl.limite_fiado INTO v_saldo, v_limite
      FROM contas c JOIN clientes cl ON cl.id = c.cliente_id
     WHERE c.cliente_id = v_cliente;

    IF v_saldo + (NEW.quantidade * NEW.preco_unit) > v_limite THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Limite de fiado do cliente excedido.';
    END IF;
  END IF;
END$$

-- Depois de gravar o item: baixa o estoque, soma no total da venda
-- e, se for fiado, soma na conta do cliente.
CREATE TRIGGER trg_item_depois AFTER INSERT ON itens_venda
FOR EACH ROW
BEGIN
  DECLARE v_forma   VARCHAR(10);
  DECLARE v_cliente INT;

  UPDATE produtos SET estoque = estoque - NEW.quantidade
   WHERE id = NEW.produto_id;

  UPDATE vendas SET total = total + (NEW.quantidade * NEW.preco_unit)
   WHERE id = NEW.venda_id;

  SELECT forma_pagamento, cliente_id INTO v_forma, v_cliente
    FROM vendas WHERE id = NEW.venda_id;

  IF v_forma = 'fiado' THEN
    UPDATE contas
       SET saldo_devedor = saldo_devedor + (NEW.quantidade * NEW.preco_unit)
     WHERE cliente_id = v_cliente;
  END IF;
END$$

-- Pagamento: não pode ser maior que a dívida.
CREATE TRIGGER trg_pagamento_antes BEFORE INSERT ON pagamentos
FOR EACH ROW
BEGIN
  DECLARE v_saldo DECIMAL(10,2);
  SELECT saldo_devedor INTO v_saldo FROM contas WHERE cliente_id = NEW.cliente_id;

  IF NEW.valor > v_saldo THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'O pagamento é maior que o valor devido pelo cliente.';
  END IF;
END$$

CREATE TRIGGER trg_pagamento_depois AFTER INSERT ON pagamentos
FOR EACH ROW
BEGIN
  UPDATE contas SET saldo_devedor = saldo_devedor - NEW.valor
   WHERE cliente_id = NEW.cliente_id;
END$$

DELIMITER ;
