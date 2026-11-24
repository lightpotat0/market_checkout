# Sistema de Controle de Estoque e Fiado

Sistema para mercado de pequeno porte: cadastro de produtos e clientes, vendas (à vista ou fiado) com baixa automática de estoque, contas dos clientes, relatórios e backup.

**Tecnologias:** Python 3.10+ · Tkinter (telas) · MySQL 8 (banco de dados)

## Estrutura

```
main.py                  inicia o programa
config.ini               usuário/senha do MySQL
requirements.txt
database/                schema.sql (tabelas e gatilhos) e dados_exemplo.sql
src/
  models/                Produto, Cliente, Venda/ItemVenda
  repositories/          SQL: conexao.py + um arquivo por assunto
  services/              regras: validação, carrinho/venda, backup, importação
  ui/                    telas Tkinter (uma aba por arquivo) e app.py
tests/                   testes automáticos (sem precisar do banco)
```

Fluxo: **ui** chama **services** (regras), que chamam **repositories** (SQL), que usam **models** (dados). As regras de estoque e fiado ficam nos gatilhos do banco.

## Instalação

1. Instale **Python** (marque *Add Python to PATH*) e **MySQL Server 8**.
2. Na pasta do projeto: `pip install -r requirements.txt`
3. Crie o banco:
   ```
   mysql -u root -p < database/schema.sql
   mysql -u root -p < database/dados_exemplo.sql      (opcional, para testar)
   ```
4. Coloque a senha do MySQL em `config.ini` (`password =`).
5. Execute: `python main.py`

No Linux, se faltar o Tkinter: `sudo apt install python3-tk`.

No PyCharm: abra a pasta do projeto, escolha o interpretador (a `.venv`), rode `pip install -r requirements.txt` no terminal e execute o `main.py`. Rode sempre a partir da raiz do projeto.

## Regras automáticas (gatilhos)

- Cada item vendido diminui o estoque e soma no total da venda.
- Venda no fiado soma na conta do cliente; exige cliente e bloqueia acima do limite.
- Venda sem estoque suficiente é recusada e a venda inteira é cancelada.
- Pagamento abate da conta e não pode ser maior que a dívida (parcial é permitido).
- Todo cliente novo ganha uma conta zerada.

# Sistema de Controle de Estoque e Fiado

Sistema para mercado de pequeno porte: cadastro de produtos e clientes, vendas (à vista ou fiado) com baixa automática de estoque, contas dos clientes, relatórios e backup.

**Tecnologias:** Python 3.10+ · Tkinter (telas) · MySQL 8 (banco de dados)

## Estrutura

```
main.py                  inicia o programa
config.ini               usuário/senha do MySQL
requirements.txt
database/                schema.sql (tabelas e gatilhos) e dados_exemplo.sql
src/
  models/                Produto, Cliente, Venda/ItemVenda
  repositories/          SQL: conexao.py + um arquivo por assunto
  services/              regras: validação, carrinho/venda, backup, importação
  ui/                    telas Tkinter (uma aba por arquivo) e app.py
tests/                   testes automáticos (sem precisar do banco)
```

Fluxo: **ui** chama **services** (regras), que chamam **repositories** (SQL), que usam **models** (dados). As regras de estoque e fiado ficam nos gatilhos do banco.

## Instalação

1. Instale **Python** (marque *Add Python to PATH*) e **MySQL Server 8**.
2. Na pasta do projeto: `pip install -r requirements.txt`
3. Crie o banco:
   ```
   mysql -u root -p < database/schema.sql
   mysql -u root -p < database/dados_exemplo.sql      (opcional, para testar)
   ```
4. Coloque a senha do MySQL em `config.ini` (`password =`).
5. Execute: `python main.py`

No Linux, se faltar o Tkinter: `sudo apt install python3-tk`.

No PyCharm: abra a pasta do projeto, escolha o interpretador (a `.venv`), rode `pip install -r requirements.txt` no terminal e execute o `main.py`. Rode sempre a partir da raiz do projeto.

## Regras automáticas (gatilhos)

- Cada item vendido diminui o estoque e soma no total da venda.
- Venda no fiado soma na conta do cliente; exige cliente e bloqueia acima do limite.
- Venda sem estoque suficiente é recusada e a venda inteira é cancelada.
- Pagamento abate da conta e não pode ser maior que a dívida (parcial é permitido).
- Todo cliente novo ganha uma conta zerada.

## Telas

Início (painel com vendas de hoje/mês, total a receber e estoque baixo) · Venda · Produtos · Estoque · Clientes · Contas (fiado) · Relatórios (estoque baixo, devedores, total vendido; exporta CSV).

## Visual

- Barra lateral escura com navegação, painel inicial e tabelas listradas.
- Cores e fontes ficam em `src/ui/tema.py` (dicionário `COR`): mude `primaria` e `lateral` para trocar a cor do sistema.
- Ícone do programa em `src/ui/assets/icone.png` (janela e barra de tarefas) e `icone.ico` (para atalho na área de trabalho: botão direito no atalho > Propriedades > Alterar ícone). Para usar outro ícone, substitua o `icone.png` por uma imagem quadrada.

## Passando os dados antigos

Salve a planilha como **CSV (separado por ponto e vírgula)**:

```
python -m src.services.importacao_service produtos produtos.csv   # nome;preco;estoque;estoque_minimo
python -m src.services.importacao_service clientes clientes.csv   # nome;telefone;limite_fiado;saldo_devedor
```

## Backup

- *Arquivo > Fazer backup agora*, ou `python -m src.services.backup_service`.
- Salva em `backups/` (mantém os 30 mais recentes). Precisa do `mysqldump` no PATH.
- Automático no Windows: *Agendador de Tarefas* > tarefa diária executando o comando acima na pasta do projeto.
- Restaurar: `mysql -u root -p mercado < backups/arquivo.sql`

## Testes

```
python -m unittest discover -s tests -t .
```

Roteiro manual (etapa 5 do estágio): vender acima do estoque; fiado sem cliente; fiado acima do limite (estoque não pode mudar); fiado dentro do limite; pagamento parcial; pagamento maior que a dívida; conferir os três relatórios.

## Limitações

- Quantidades são inteiras (unidades). Venda por peso exigiria `quantidade DECIMAL`.
- Não há login de usuários.
