-- USUÁRIOS
CREATE TABLE usuario (
    id          SERIAL PRIMARY KEY,
    nome        VARCHAR(100) NOT NULL,
    login       VARCHAR(50)  NOT NULL UNIQUE,
    senha_hash  VARCHAR(100) NOT NULL,
    perfil      VARCHAR(15)  NOT NULL
                CHECK (perfil IN ('administrador', 'vendedor')),
    ativo       BOOLEAN NOT NULL DEFAULT TRUE
);

-- CATEGORIA E FORNECEDOR
CREATE TABLE categoria (
    id    SERIAL PRIMARY KEY,
    nome  VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE fornecedor (
    id        SERIAL PRIMARY KEY,
    nome      VARCHAR(100) NOT NULL,
    cnpj      VARCHAR(18) UNIQUE,
    telefone  VARCHAR(20)
);

-- PRODUTO
CREATE TABLE produto (
    id              SERIAL PRIMARY KEY,
    codigo_barras   VARCHAR(20) UNIQUE,
    nome            VARCHAR(120) NOT NULL,
    categoria_id    INT REFERENCES categoria(id),
    fornecedor_id   INT REFERENCES fornecedor(id),
    preco_custo     NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (preco_custo >= 0),
    preco_venda     NUMERIC(10,2) NOT NULL CHECK (preco_venda >= 0),
    estoque_atual   NUMERIC(10,3) NOT NULL DEFAULT 0 CHECK (estoque_atual >= 0),
    estoque_minimo  NUMERIC(10,3) NOT NULL DEFAULT 0,
    ativo           BOOLEAN NOT NULL DEFAULT TRUE
);

-- HISTÓRICO DE ESTOQUE
CREATE TABLE movimentacao_estoque (
    id          SERIAL PRIMARY KEY,
    produto_id  INT NOT NULL REFERENCES produto(id),
    tipo        VARCHAR(10) NOT NULL CHECK (tipo IN ('entrada', 'saida', 'ajuste')),
    quantidade  NUMERIC(10,3) NOT NULL CHECK (quantidade > 0),
    data_hora   TIMESTAMP NOT NULL DEFAULT NOW(),
    usuario_id  INT REFERENCES usuario(id)
);

-- CLIENTE
CREATE TABLE cliente (
    id            SERIAL PRIMARY KEY,
    nome          VARCHAR(100) NOT NULL,
    cpf           VARCHAR(14) UNIQUE,
    telefone      VARCHAR(20),
    limite_fiado  NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (limite_fiado >= 0),
    ativo         BOOLEAN NOT NULL DEFAULT TRUE
);

-- VENDA E ITENS
CREATE TABLE venda (
    id               SERIAL PRIMARY KEY,
    cliente_id       INT REFERENCES cliente(id),
    usuario_id       INT NOT NULL REFERENCES usuario(id),
    data_hora        TIMESTAMP NOT NULL DEFAULT NOW(),
    total            NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (total >= 0),
    forma_pagamento  VARCHAR(10) NOT NULL
                     CHECK (forma_pagamento IN ('dinheiro', 'cartao', 'pix', 'fiado')),
    -- fiado exige cliente (RN03)
    CHECK (forma_pagamento <> 'fiado' OR cliente_id IS NOT NULL)
);

CREATE TABLE item_venda (
    id              SERIAL PRIMARY KEY,
    venda_id        INT NOT NULL REFERENCES venda(id) ON DELETE CASCADE,
    produto_id      INT NOT NULL REFERENCES produto(id),
    quantidade      NUMERIC(10,3) NOT NULL CHECK (quantidade > 0),
    preco_unitario  NUMERIC(10,2) NOT NULL CHECK (preco_unitario >= 0)
);

-- FIADO
CREATE TABLE conta_receber (
    id          SERIAL PRIMARY KEY,
    venda_id    INT NOT NULL UNIQUE REFERENCES venda(id),
    cliente_id  INT NOT NULL REFERENCES cliente(id),
    valor       NUMERIC(10,2) NOT NULL CHECK (valor > 0),
    vencimento  DATE NOT NULL,
    status      VARCHAR(10) NOT NULL DEFAULT 'aberta'
                CHECK (status IN ('aberta', 'paga'))
);

CREATE TABLE pagamento (
    id                SERIAL PRIMARY KEY,
    conta_receber_id  INT NOT NULL REFERENCES conta_receber(id),
    valor             NUMERIC(10,2) NOT NULL CHECK (valor > 0),
    data_pagamento    TIMESTAMP NOT NULL DEFAULT NOW(),
    usuario_id        INT REFERENCES usuario(id)
);

-- ÍNDICES
CREATE INDEX idx_produto_nome      ON produto(nome);
CREATE INDEX idx_item_venda_venda  ON item_venda(venda_id);
CREATE INDEX idx_venda_data        ON venda(data_hora);
CREATE INDEX idx_conta_cliente     ON conta_receber(cliente_id, status);
CREATE INDEX idx_pagamento_conta   ON pagamento(conta_receber_id);