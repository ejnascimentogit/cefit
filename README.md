# Cefit

Venda, estoque, entrada e saída, contas a receber, relatório de pagamentos, despesas e resumo da loja de roupas de academia da Jeane.

## Situação

- `index.html` é a tela completa, em um arquivo só, pronta para o GitHub Pages.
- No Pages **os dados ficam no navegador de cada aparelho** (`localStorage`, chave `cefit-dados`). Aparelhos diferentes não conversam entre si. Na primeira vez, a pessoa abre a planilha de estoque (.xlsx) ou uma cópia guardada; depois, usa Guardar cópia e Abrir cópia. A planilha é lida no próprio aparelho, com a biblioteca ExcelJS.
- **Cópia automática (desligada por padrão; aparece abrindo o link com `?copia`):** cada aparelho pode enviar os dados, sozinho, para o repositório **privado** `ejnascimentogit/cefit-dados`, em `aparelhos/NOME.json`. Usa um código de acesso (fine-grained token) digitado no aparelho e restrito a esse repositório, com permissão Contents. O código nunca fica neste repositório. A página se recusa a enviar se o `cefit-dados` estiver público.
- Dentro do Claude, a mesma página usa o banco da própria página.
- **Nunca envie para cá** a planilha, o arquivo de dados da loja nem as cópias: têm nomes de clientes e dívidas.
- Próximas etapas: banco no Supabase, login por pessoa e publicação no Cloudflare.

## Como os dados funcionam

Valores sempre em centavos. O saldo de estoque não é gravado, é calculado:

    quantidade inicial + entradas - saídas - vendas não canceladas (menos devoluções)

| Coleção | Conteúdo |
|---|---|
| `base` | carga inicial da planilha: produtos, vendas, movs e despesas |
| `produtos` | peças novas ou editadas (substituem a da base com o mesmo id) |
| `vendas` | uma venda por registro, com os itens, o desconto e o valor pago na hora |
| `movs` | entradas e saídas que não são venda |
| `pagamentos` | recebimentos de vendas a prazo, com a divisão por venda |
| `despesas` | gastos da loja |

Margem = (venda - custo) / venda.

## Para trocar o banco

A tela usa só `claude.use('db')`, com `doc(caminho).set(dados)` e `collection(nome).onSnapshot(retorno)`, e `claude.use('downloads')`, com `save`. Esses são os pontos a substituir.

## Temas e cores

Segue a lógica do Estúdio de Temas do Task Full. A escolha fica em cada navegador (`localStorage`, chaves `cefit-*`). `testes/cores.py` confere o contraste mínimo de 4,5.

## Importar a planilha

Precisa de Python com `openpyxl`. A planilha e os arquivos gerados têm nomes de clientes e ficam fora do repositório (`.gitignore`).

    python importador/gerar_carga.py CAMINHO_DA_PLANILHA.xlsx

O status de cada peça vem da cor da letra: vermelho é falta pagar, azul é pago, verde é cadastro incompleto.

## Testar

Depois de gerar a carga, com `playwright` instalado e o Chrome em `/usr/bin/google-chrome`:

    python testes/fluxo.py
