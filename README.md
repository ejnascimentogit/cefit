# Cefit

Venda, estoque, entrada e saída, contas a receber, relatório de pagamentos, despesas e resumo da loja de roupas de academia da Jeane.

Documentação completa, com decisões, operação e pendências: [DOCUMENTACAO-CEFIT.md](DOCUMENTACAO-CEFIT.md).

## Situação

- `index.html` é a tela completa, em um arquivo só, publicada no GitHub Pages: https://ejnascimentogit.github.io/cefit/
- **Login e dados no Supabase**, projeto `cefit` (separado do `gestao-otica`). Tudo é salvo na hora e aparece para toda a equipe.
- A estrutura do banco está em `banco/`. Só quem está na tabela `equipe` lê ou grava. Ninguém apaga linhas pela página, e cada alteração guarda a versão anterior em `privado.historico`.
- A URL e a chave `sb_publishable_` que estão no `index.html` são públicas por natureza. **Nunca coloque aqui** a chave `service_role` ou `sb_secret_`, senhas, planilhas ou cópias de dados.
- Dentro do Claude, a mesma página usa o banco da própria página. Com `NUVEM.url` vazio, ela volta a guardar os dados só no navegador.
- Próximas etapas: perfis (quem vê custo e lucro) e publicação no Cloudflare.

### Incluir alguém na equipe

1. No painel do Supabase, em Authentication > Users, crie o usuário com e-mail e senha.
2. No SQL Editor: `insert into public.equipe (user_id, nome, papel) select id, 'Nome', 'vendedora' from auth.users where email = 'EMAIL';`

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
