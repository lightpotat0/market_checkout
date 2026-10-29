Requisitos funcionais

RF01: Fazer login com perfil de administrador ou vendedor.
RF02: Cadastrar, editar, excluir e buscar produtos, categorias e fornecedores.
RF03: Cadastrar clientes com limite de fiado.
RF04: Registrar entrada de mercadoria no estoque.
RF05: Registrar vendas à vista ou no fiado.
RF06: Diminuir o estoque automaticamente a cada venda.
RF07: Lançar na conta do cliente o valor das compras no fiado.
RF08: Registrar pagamento total ou parcial das contas.
RF09: Gerar relatórios de vendas, estoque baixo e clientes devendo.

Regras de negócio

RN01: Não permitir vender produto sem estoque.
RN02: Não permitir fiado acima do limite do cliente.
RN03: Fiado só para cliente cadastrado.
RN04: A venda, a baixa do estoque e o lançamento do fiado acontecem juntos, ou nenhum acontece.
RN05: Só o administrador pode excluir registros e alterar preços.

Requisitos não funcionais

RNF01: Senhas guardadas com hash.
RNF02: Backup automático do banco.
RNF03: Interface simples, para usar sem treinamento longo.
Modelo lógico (as tabelas)
usuario            (id, nome, login, senha_hash, perfil, ativo)
categoria          (id, nome)
fornecedor         (id, nome, cnpj, telefone)
produto            (id, codigo_barras, nome, categoria_id, fornecedor_id,
                    preco_custo, preco_venda, estoque_atual, estoque_minimo, ativo)
movimentacao_estoque (id, produto_id, tipo, quantidade, data_hora, usuario_id)
cliente            (id, nome, cpf, telefone, limite_fiado, ativo)
venda              (id, cliente_id, usuario_id, data_hora, total, forma_pagamento)
item_venda         (id, venda_id, produto_id, quantidade, preco_unitario)
conta_receber      (id, venda_id, cliente_id, valor, vencimento, status)
pagamento          (id, conta_receber_id, valor, data_pagamento, usuario_id)
Relacionamentos
Uma categoria tem vários produtos.
Um fornecedor fornece vários produtos.
Uma venda tem vários itens, e cada item é de um produto (relação N:N entre venda e produto, resolvida pela tabela item_venda).
Um cliente pode ter várias vendas. Na venda à vista, cliente_id pode ficar vazio.
Uma venda no fiado gera uma conta a receber.
Uma conta pode ter vários pagamentos (por isso o pagamento parcial funciona).
Cada mudança no estoque (entrada ou venda) fica registrada em movimentacao_estoque, o que dá um histórico.