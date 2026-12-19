# Documentação Técnica — Cefit

Atualizada em 15/12/2026. O `README.md` é o resumo; este arquivo explica as decisões e como cuidar do sistema.

## 1. O que é

Sistema de venda e estoque da Cefit, loja de roupas de academia. Substitui uma planilha em que cada linha era uma peça e a **cor da letra** dizia se estava disponível, vendida sem pagar ou paga.

| Item | Onde está |
|---|---|
| Endereço | **https://cefit.pages.dev** (Cloudflare Pages, projeto `cefit`, build: `mkdir -p site && cp index.html site/`, saída `site`) |
| Código | GitHub `ejnascimentogit/cefit` (público), ramo `main` |
| Hospedagem | GitHub Pages: todo envio ao `main` atualiza o site em 1 a 2 minutos |
| Cloudflare (antigo) | Worker `cefit` ligado ao `main` (`wrangler.jsonc`). Só o `index.html` é publicado (`.assetsignore`) |
| Banco e login | Supabase, projeto `cefit`, região São Paulo, plano grátis. Separado do `gestao-otica` e da `implantation` |
| Estado | Em uso desde 15/12/2026 |

## 2. Telas

| Tela | O que faz |
|---|---|
| Vender | Busca por nome, cor, tamanho ou código, carrinho, desconto, Pix, dinheiro, cartão ou a prazo com entrada e vencimento. Gera recibo em imagem para o WhatsApp, desenhado no próprio aparelho, e também em texto |
| Estoque | Lista, filtro de cadastro incompleto, peça nova, edição com margem e separação de peças agrupadas |
| Entrada e saída | Compra, devolução, permuta, uso próprio, defeito e acerto, com data. Em compra e devolução ao fornecedor: fornecedor, custo de cada e nota. O histórico mostra quando foi lançado. A venda dá baixa sozinha |
| Filtro de período | Em Entrada e saída, A receber (por vencimento ou compra), Vendas, Despesas e Resumo: hoje, 7 dias, mês, mês passado, ano ou datas escolhidas. O que não tem data fica de fora e a tela avisa quantos |
| A receber | Cartões Quem deve, Vencidos e Pagamentos recebidos. Dívida por cliente, datas de compra e vencimento, pagamento parcial, e a lista de pagamentos com busca e total por forma |
| Relatório | Falta pagar, venceu, está para vencer, sem data e já pagou. Filtro por data da compra, vencimento ou pagamento (hoje, 7 dias, mês, mês passado, próximo mês, ano ou datas escolhidas). Copia para o WhatsApp e baixa planilha |
| Clientes | Cadastro com nome, telefone/WhatsApp, Instagram, aniversário, endereço e observação. Busca por nome, telefone ou Instagram, filtro de quem deve e de cadastro incompleto, e Juntar dois cadastros da mesma pessoa. A venda escolhe o cliente da lista ou cadastra um novo |
| Vendas | Recibo, total, pago e falta. Acrescentar peça a uma venda já feita, a pagar ou paga na hora. Corrigir cliente, vendedora e datas, devolver peça e cancelar |
| Despesas | Fornecedor ou pago a, quem pagou e data, com a hora do lançamento. Botão Abrir: muda descrição, valor, data, fornecedor e quem pagou, ou apaga (pede confirmação) |
| Histórico de alterações | No menu, só para quem tem papel `dona` (Jeane). Mostra inclusão, alteração, cancelamento e exclusão de tudo, com quem fez, quando e o que mudou. Filtros por data, tipo e busca. Ninguém apaga pelo site |
| Menu do topo | Botão com o nome de quem entrou: Cores, Trocar senha e Sair. O aviso do topo só aparece quando cai a internet |
| Despesas e Resumo | Gastos, vendas, recebido, lucro, margem, por vendedora e por seção |
| Cores | 13 temas, círculo cromático e modo claro ou escuro, na lógica do Estúdio de Temas do Taskfull. Vale por aparelho |

## 3. Arquitetura

Um único `index.html`, sem etapa de compilação. Bibliotecas externas, com versão fixa e verificação de integridade: `supabase-js` 2.57.4 e `exceljs` 4.4.0 (baixada só ao abrir uma planilha).

A tela conversa com os dados por uma interface pequena (`doc().set()` e `collection().onSnapshot()`), com três modos:

1. **Nuvem** (em uso): login e Supabase. Liga quando `NUVEM.url` está preenchido.
2. **Aparelho**: dados no `localStorage`. Entra quando `NUVEM.url` está vazio. Tem cópia manual e uma cópia automática para repositório privado, desligada por padrão.
3. **Dentro do Claude**: usa o banco da própria página. Foi o primeiro protótipo, e os dados de lá **não** conversam com os da nuvem.

## 4. Banco

Estrutura completa em `banco/001_cefit.sql`, aplicada como a migração `cefit_inicial`.

| Tabela | Conteúdo |
|---|---|
| `public.equipe` | Quem tem acesso: usuário, nome e papel (`dona`, `vendedora`, `suporte`) |
| `public.registros` | Todos os dados da loja: `colecao`, `id`, `dados` (JSON), quem gravou e quando |
| `privado.historico` | Versão anterior de cada registro alterado. Não é acessível pela página |

Coleções em `registros`: `base` (carga da planilha, não muda), `produtos`, `vendas`, `movs`, `pagamentos`, `despesas` e `clientes` (desde 18/12/2026, `banco/002_clientes.sql`).

A venda guarda o nome e o `cid` do cliente. As vendas antigas, que só têm o nome, são ligadas ao cadastro pelo nome ou pelos nomes antigos (`nomes`), então renomear ou juntar clientes não reescreve as vendas. Um cliente juntado fica `apagado`, e o id dele entra em `ids` do que ficou. Um registro em `produtos`, `vendas`, `movs` ou `despesas` com o mesmo `id` de um item da `base` vale no lugar dele.

A função `carregar_loja` faz a primeira carga inteira de uma vez e só funciona com o banco vazio.

## 5. Regras de negócio

- **Dinheiro sempre em centavos**, como número inteiro.
- **O saldo de estoque nunca é gravado, é calculado:** quantidade inicial + entradas − saídas − vendas não canceladas, descontadas as devoluções. Por isso duas pessoas podem vender ao mesmo tempo sem uma apagar a baixa da outra.
- **Cancelar não apaga:** a venda fica marcada, as peças voltam e o valor sai dos totais.
- **Margem = (venda − custo) ÷ venda.** O ganho sobre o custo aparece à parte, para não confundir.
- **Lucro no Resumo** é o das peças vendidas, antes das despesas.
- **Pagamento de cliente com várias compras** abate primeiro as mais antigas com data.
- **Códigos próprios** (`CF0001` em diante): os códigos de barras da planilha se repetiam em peças diferentes.

## 6. O que veio da planilha

- Cor da letra: vermelho é falta pagar, azul é pago, verde é cadastro incompleto.
- Entraram 183 modelos, 47 vendas, 3 permutas e 31 despesas.
- As vendas antigas **não têm data**, porque a planilha só tinha a data em que a loja comprou a peça. Elas só aparecem em "Desde o começo" no Resumo, até alguém preencher.
- 14 linhas sem quantidade nem preço ficaram de fora.
- Três linhas de despesa são compra de mercadoria. Se as mesmas peças estiverem no estoque, o custo está contado duas vezes.

## 7. Segurança

- Sem login, ninguém lê nem grava. Com login, só quem está em `equipe`.
- Pela página não é possível apagar linhas, mudar a carga inicial nem se incluir na equipe.
- A URL e a chave `sb_publishable_` no `index.html` são públicas por natureza. **Nunca** coloque no repositório: `service_role`, `sb_secret_`, senhas, planilhas, cópias de dados ou nomes de clientes.
- Hoje **todo mundo da equipe vê tudo**, inclusive custo e lucro. O papel já é gravado, mas ainda não limita nada.

## 8. Operação

**Incluir alguém**

1. Supabase > projeto `cefit` > Authentication > Users > Add user, com **Auto Confirm User** marcado.
2. No SQL Editor:

       insert into public.equipe (user_id, nome, papel)
       select id, 'NOME', 'vendedora' from auth.users where email = 'EMAIL';

**Tirar o acesso:** `delete from public.equipe where nome = 'NOME';`. O que a pessoa lançou continua.

**Esqueceu a senha:** a página não envia e-mail de recuperação. Quem administra define uma senha nova no Supabase, e a pessoa troca depois em **Trocar senha**.

**Ver o que mudou em um registro:**

    select trocado_em, dados from privado.historico where colecao = 'vendas' and id = 'ID' order by n desc;

**Cópia de segurança:** o plano grátis do Supabase não inclui backup automático. Para copiar, exporte `registros`, `equipe` e `historico` pelo painel e guarde em lugar privado. Faça isso antes de qualquer mudança no banco.

**Voltar uma versão do site:** reverta o commit no `main`. Os dados não são afetados.

**Pausa:** o plano grátis pausa o projeto depois de cerca de uma semana sem uso. Basta reativar no painel.

## 9. Testes

| Comando | O que confere |
|---|---|
| `python testes/nuvem.py CARGA.json supabase.js` | Login, gravação, outra pessoa vendo a venda, queda de internet |
| `python testes/local.py CARGA.json [PLANILHA.xlsx]` | Modo aparelho, cópias e leitura da planilha |
| `python testes/fluxo.py` | Venda, prazo, devolução, cancelamento, estoque e relatório |
| `python testes/recibo.py` | Recibo em imagem, cópia no computador e envio no celular |
| `python testes/fornecedor.py` | Fornecedor, data e custo na entrada, fornecedor na despesa e compras por fornecedor |
| `python testes/clientes.py` | Cadastro, renomear, juntar e venda com cliente novo ou existente |
| `python testes/datas.py` | Filtro de período nas outras telas |
| `python testes/relatorio.py` | Filtros de data do relatório |
| `python testes/cores.py` | Contraste mínimo de 4,5 nos temas |
| `psql -f testes/banco.sql` | Regras de acesso, em um Postgres vazio e descartável. **Nunca no banco de produção** |

`local.py` com planilha precisa da variável `EXCELJS` apontando para o arquivo da biblioteca. `CARGA.json` tem dados reais e nunca vai para o repositório.

## 10. Decisões

| Decisão | Motivo |
|---|---|
| Projeto Supabase próprio, e não um schema no `gestao-otica` | Usuários, regras e problemas de um sistema não alcançam o outro |
| Dados em JSON em uma tabela só | Aproveitou a tela já validada e colocou a loja no ar no mesmo dia. Se precisar de relatórios em SQL ou integração, vale separar em tabelas |
| GitHub Pages primeiro | Link direto, sem custo. O Cloudflare fica para depois |

## 11. Pendências

- [ ] Criar e liberar o usuário de suporte
- [ ] Fechar o cadastro livre no Supabase (Allow new users to sign up)
- [ ] Definir se o repositório continua público. Se virar privado, o GitHub Pages no plano grátis sai do ar, então o site precisa ir antes para o Cloudflare
- [ ] Apagar do histórico do repositório o primeiro nome de um cliente, que entrou por engano em um arquivo de teste antigo
- [ ] Rotina de cópia de segurança do banco
- [ ] Esconder custo, lucro e despesas das vendedoras, se a loja quiser
- [ ] Preencher as datas das vendas antigas e completar os cadastros (com a loja)
- [ ] Publicar no Cloudflare


## Histórico de alterações (18/12/2026)

- `banco/003_auditoria.sql`: tabela `privado.auditoria`, gatilho `registrar` em `public.registros` e função `public.auditoria_ler(de, ate)`, que só responde para papel `dona`.
- Antes de aplicar: cópia em `privado.copia_20261218b_registros`, `_equipe` e `_historico`.
- Ponto de partida: 89 alterações antigas de `privado.historico` e a situação de 219 registros em 18/12/2026.
- Teste das regras: `psql -f testes/auditoria.sql` num Postgres vazio.

## Nova pessoa na equipe

1. No Supabase do projeto `cefit`: Authentication > Users > Add user > Create new user, com e-mail, senha e Auto Confirm.
2. Incluir em `public.equipe` (user_id, nome, papel). Papel `dona` vê o histórico; qualquer outro papel lança e consulta normalmente.


## Catálogo para clientes e fotos (19/12/2026)

- Endereço público: **https://cefit.pages.dev/?catalogo**. Sem login. Abre só o catálogo, o resto do sistema nem roda.
- Mostra um cartão por modelo (mesma descrição e seção), com os tamanhos que têm estoque, sem a quantidade. Peça sem preço, sem estoque ou com "Mostrar no catálogo" desligado não aparece. Peças com foto vêm primeiro.
- O cliente escolhe tamanhos, revisa o pedido e toca em "Pedir pelo WhatsApp": abre conversa com a Jeane (55 81 9949-5512, constante `ZAP` no topo do bloco do catálogo) com a lista, o total e o nome.
- Dados: função `public.catalogo()` (`banco/004_catalogo.sql`), liberada para quem não está logado, devolve só id, descrição, tamanho, seção, preço, foto e estoque. Custo, fornecedor, clientes e vendas não saem. Teste: `psql -f testes/catalogo.sql`.
- Fotos: pasta pública `fotos` no Storage do Supabase (`banco/005_fotos.sql`), até 2 MB, só a equipe envia ou apaga. Na tela da peça: Pôr foto, Trocar foto, Remover foto e Mostrar no catálogo. A foto é reduzida no aparelho (1000 px, JPEG) antes de subir e vai também para os outros tamanhos do mesmo modelo que não têm foto.
- Menu > Catálogo para clientes: abrir, copiar o link e mandar pelo WhatsApp, e quantas peças com estoque ainda estão sem foto.
- Cópia antes da mudança: `privado.copia_20261219_registros` e `_equipe`.
- Teste da tela: `python testes/catalogo.py`.
