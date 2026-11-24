-- Dados de exemplo apenas para TESTAR o sistema (opcional).
-- Uso:  mysql -u root -p < dados_exemplo.sql
USE mercado;

INSERT INTO produtos (nome, preco, estoque, estoque_minimo) VALUES
  ('Arroz 1kg',        5.50, 40, 10),
  ('Feijão 1kg',       7.80, 30, 10),
  ('Açúcar 1kg',       4.90,  8, 10),
  ('Óleo de soja 900ml', 8.20, 25,  5),
  ('Café 500g',       16.90, 12,  4),
  ('Leite 1L',         5.20, 50, 12),
  ('Sabão em pó 1kg', 12.50,  3,  5);

INSERT INTO clientes (nome, telefone, limite_fiado) VALUES
  ('Maria das Dores',  '(88) 99999-0001', 200.00),
  ('José Raimundo',    '(88) 99999-0002', 100.00),
  ('Ana Paula',        '(88) 99999-0003', 300.00);
