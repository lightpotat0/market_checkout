-- 1) AO INSERIR ITEM: confere estoque, dá baixa e registra a saída
CREATE OR REPLACE FUNCTION fn_baixa_estoque()
RETURNS TRIGGER AS $$
DECLARE
    v_estoque NUMERIC;
    v_usuario INT;
BEGIN
    SELECT estoque_atual INTO v_estoque
    FROM produto WHERE id = NEW.produto_id FOR UPDATE;

    IF v_estoque < NEW.quantidade THEN
        RAISE EXCEPTION 'Estoque insuficiente para o produto %. Disponível: %',
            NEW.produto_id, v_estoque;
    END IF;

    UPDATE produto
       SET estoque_atual = estoque_atual - NEW.quantidade
     WHERE id = NEW.produto_id;

    SELECT usuario_id INTO v_usuario FROM venda WHERE id = NEW.venda_id;

    INSERT INTO movimentacao_estoque (produto_id, tipo, quantidade, usuario_id)
    VALUES (NEW.produto_id, 'saida', NEW.quantidade, v_usuario);

    -- soma o item no total da venda
    UPDATE venda
       SET total = total + (NEW.quantidade * NEW.preco_unitario)
     WHERE id = NEW.venda_id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_baixa_estoque
AFTER INSERT ON item_venda
FOR EACH ROW EXECUTE FUNCTION fn_baixa_estoque();


-- 2) AO REGISTRAR ENTRADA NO ESTOQUE: soma no produto
CREATE OR REPLACE FUNCTION fn_entrada_estoque()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.tipo = 'entrada' THEN
        UPDATE produto
           SET estoque_atual = estoque_atual + NEW.quantidade
         WHERE id = NEW.produto_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_entrada_estoque
AFTER INSERT ON movimentacao_estoque
FOR EACH ROW EXECUTE FUNCTION fn_entrada_estoque();


-- 3) AO PAGAR: fecha a conta quando o total pago cobre o valor
CREATE OR REPLACE FUNCTION fn_atualiza_conta()
RETURNS TRIGGER AS $$
DECLARE
    v_valor NUMERIC;
    v_pago  NUMERIC;
BEGIN
    SELECT valor INTO v_valor FROM conta_receber WHERE id = NEW.conta_receber_id;
    SELECT COALESCE(SUM(valor), 0) INTO v_pago
      FROM pagamento WHERE conta_receber_id = NEW.conta_receber_id;

    IF v_pago > v_valor THEN
        RAISE EXCEPTION 'Pagamento maior que o saldo da conta.';
    END IF;

    IF v_pago = v_valor THEN
        UPDATE conta_receber SET status = 'paga'
         WHERE id = NEW.conta_receber_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_atualiza_conta
AFTER INSERT ON pagamento
FOR EACH ROW EXECUTE FUNCTION fn_atualiza_conta();