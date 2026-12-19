\set ON_ERROR_STOP on
create role anon; create role authenticated; create schema auth; grant usage on schema auth to anon, authenticated;
create table auth.users(id uuid primary key, email text);
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.sub', true), '')::uuid $$;
alter default privileges in schema public grant all on tables to anon, authenticated;
create publication supabase_realtime;
\i banco/001_cefit.sql
\i banco/002_clientes.sql
insert into auth.users values ('00000000-0000-0000-0000-000000000001','jeane'),('00000000-0000-0000-0000-000000000002','claudia'),('00000000-0000-0000-0000-000000000003','estranho');
insert into public.equipe(user_id,nome,papel) values ('00000000-0000-0000-0000-000000000001','Jeane','dona'),('00000000-0000-0000-0000-000000000002','Claudia','vendedora');
set role authenticated; set request.sub='00000000-0000-0000-0000-000000000001';
select public.carregar_loja('{"base":{"produtos":{"itens":[1]}},"vendas":{"v1":{"cliente":"Ana","itens":[]}}}');
reset role;
\i banco/003_auditoria.sql
create function pg_temp.falha(q text) returns text language plpgsql as $$ begin execute q; return 'PASSOU (ruim): '||q; exception when others then return 'ok, barrou: '||sqlerrm; end $$;
set role authenticated; set request.sub='00000000-0000-0000-0000-000000000002';
insert into public.registros(colecao,id,dados) values('vendas','v2','{"cliente":"Bia","itens":[]}');
update public.registros set dados=dados||'{"cancelada":true}' where id='v2';
update public.registros set dados=dados||'{"pago":100}' where id='v1';
update public.registros set dados=dados where id='v1';
select pg_temp.falha('select * from public.auditoria_ler()');
select pg_temp.falha('select * from privado.auditoria');
select pg_temp.falha('delete from privado.auditoria');
set request.sub='00000000-0000-0000-0000-000000000003'; select pg_temp.falha('select * from public.auditoria_ler()');
reset role; set role anon; select pg_temp.falha('select * from public.auditoria_ler()');
reset role; set role authenticated; set request.sub='00000000-0000-0000-0000-000000000001';
select nome, acao, colecao, id, depois->>'cliente' cliente from public.auditoria_ler() order by n;
select count(*) as hoje from public.auditoria_ler(current_date, current_date);
