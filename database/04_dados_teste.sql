-- a senha abaixo é só um texto de exemplo; no projeto o Python vai gerar o hash com bcrypt
INSERT INTO usuario (nome, login, senha_hash, perfil) VALUES
('Administrador', 'admin', 'TROCAR_PELO_HASH', 'administrador'),
('Maria Vendedora', 'maria', 'TROCAR_PELO_HASH', 'vendedor');

INSERT INTO categoria (nome) VALUES
('Mercearia'), ('Bebidas'), ('Limpeza'), ('Hortifruti');

INSERT INTO fornecedor (nome, cnpj, telefone) VALUES
('Distribuidora Nordeste', '11.111.111/0001-11', '(88) 99999-0001'),
('Bebidas do Cariri',      '22.222.222/0001-22', '(88) 99999-0002');

INSERT INTO produto (codigo_barras, nome, categoria_id, fornecedor_id,
                     preco_custo, preco_venda, estoque_minimo) VALUES
('7891000100103', 'Arroz 5kg',        1, 1, 22.00, 29.90, 10),
('7891000200205', 'Feijão 1kg',       1, 1,  6.50,  9.50, 10),
('7891000300307', 'Refrigerante 2L',  2, 2,  6.00,  9.00, 12),
('7891000400409', 'Detergente',       3, 1,  1.80,  2.99, 20);

-- entrada inicial de estoque (a trigger soma no produto)
INSERT INTO movimentacao_estoque (produto_id, tipo, quantidade, usuario_id) VALUES
(1, 'entrada', 50, 1), (2, 'entrada', 60, 1),
(3, 'entrada', 40, 1), (4, 'entrada', 100, 1);

INSERT INTO cliente (nome, cpf, telefone, limite_fiado) VALUES
('João da Silva',  '111.111.111-11', '(88) 98888-0001', 300.00),
('Ana Souza',      '222.222.222-22', '(88) 98888-0002', 150.00);