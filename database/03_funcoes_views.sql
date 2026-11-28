-- SALDO DEVEDOR DE UM CLIENTE
CREATE OR REPLACE FUNCTION fn_saldo_devedor(p_cliente INT)
RETURNS NUMERIC AS $$
    SELECT COALESCE(SUM(c.valor), 0) - COALESCE(SUM(p.pago), 0)
    FROM conta_receber c
    LEFT JOIN (
        SELECT conta_receber_id, SUM(valor) AS pago
        FROM pagamento GROUP BY conta_receber_id
    ) p ON p.conta_receber_id = c.id
    WHERE c.cliente_id = p_cliente AND c.status = 'aberta';
$$ LANGUAGE sql;


-- FINALIZA UMA VENDA NO FIADO: confere o limite e cria a conta a receber
CREATE OR REPLACE PROCEDURE sp_finalizar_fiado(p_venda INT, p_dias INT DEFAULT 30)
LANGUAGE plpgsql AS $$
DECLARE
    v_cliente INT;
    v_total   NUMERIC;
    v_limite  NUMERIC;
    v_saldo   NUMERIC;
BEGIN
    SELECT cliente_id, total INTO v_cliente, v_total
      FROM venda WHERE id = p_venda;

    SELECT limite_fiado INTO v_limite FROM cliente WHERE id = v_cliente;
    v_saldo := fn_saldo_devedor(v_cliente);

    IF v_saldo + v_total > v_limite THEN
        RAISE EXCEPTION 'Limite de fiado excedido. Limite: %, saldo atual: %, compra: %',
            v_limite, v_saldo, v_total;
    END IF;

    INSERT INTO conta_receber (venda_id, cliente_id, valor, vencimento)
    VALUES (p_venda, v_cliente, v_total, CURRENT_DATE + p_dias);
END;
$$;


-- VIEWS PARA RELATÓRIOS
CREATE VIEW vw_estoque_baixo AS
SELECT id, nome, estoque_atual, estoque_minimo
FROM produto
WHERE ativo AND estoque_atual <= estoque_minimo;

CREATE VIEW vw_clientes_devendo AS
SELECT cl.id, cl.nome, cl.telefone,
       fn_saldo_devedor(cl.id) AS saldo_devedor,
       MIN(c.vencimento) AS vencimento_mais_antigo
FROM cliente cl
JOIN conta_receber c ON c.cliente_id = cl.id AND c.status = 'aberta'
GROUP BY cl.id, cl.nome, cl.telefone;

CREATE VIEW vw_vendas_por_dia AS
SELECT data_hora::date AS dia,
       COUNT(*)        AS qtd_vendas,
       SUM(total)      AS total_vendido
FROM venda
GROUP BY data_hora::date
ORDER BY dia DESC;