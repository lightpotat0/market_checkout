BEGIN;
INSERT INTO venda (cliente_id, usuario_id, forma_pagamento) VALUES (1, 2, 'fiado');
INSERT INTO item_venda (venda_id, produto_id, quantidade, preco_unitario)
VALUES (currval('venda_id_seq'), 1, 2, 29.90),
       (currval('venda_id_seq'), 3, 3, 9.00);
CALL sp_finalizar_fiado(currval('venda_id_seq'));
COMMIT;

SELECT * FROM vw_clientes_devendo;   -- João deve 86,80
SELECT * FROM produto;               -- estoque do arroz e refri diminuiu

-- pagamento parcial
INSERT INTO pagamento (conta_receber_id, valor, usuario_id) VALUES (1, 50, 1);
SELECT fn_saldo_devedor(1);          -- 36,80 (já considera o pagamento)