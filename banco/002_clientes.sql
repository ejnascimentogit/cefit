-- 18/12/2026: cadastro de clientes. Antes, cópia em privado.copia_20261218_registros e privado.copia_20261218_equipe.
alter table public.registros drop constraint registros_colecao_check;
alter table public.registros add constraint registros_colecao_check check (colecao in ('base', 'produtos', 'vendas', 'movs', 'pagamentos', 'despesas', 'clientes'));
