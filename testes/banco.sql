\set ON_ERROR_STOP on
create role anon; create role authenticated; create schema auth; grant usage on schema auth to anon, authenticated;
create table auth.users(id uuid primary key, email text);
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.sub', true), '')::uuid $$;
alter default privileges in schema public grant all on tables to anon, authenticated;
create publication supabase_realtime;
\i banco/001_cefit.sql
insert into auth.users values ('00000000-0000-0000-0000-000000000001','jeane'),('00000000-0000-0000-0000-000000000002','estranho');
insert into public.equipe(user_id,nome,papel) values ('00000000-0000-0000-0000-000000000001','Jeane','dona');
create function pg_temp.falha(q text) returns text language plpgsql as $$ begin execute q; return 'PASSOU (ruim): '||q; exception when others then return 'ok, barrou: '||sqlerrm; end $$;
set role anon; select pg_temp.falha('select * from public.registros'); select pg_temp.falha($$select public.carregar_loja('{}')$$);
reset role; set role authenticated; set request.sub='00000000-0000-0000-0000-000000000002';
select pg_temp.falha($$insert into public.registros(colecao,id,dados) values('vendas','x','{}')$$);
select pg_temp.falha($$insert into public.equipe(user_id,nome) values('00000000-0000-0000-0000-000000000002','eu')$$);
set request.sub='00000000-0000-0000-0000-000000000001';
select public.carregar_loja('{"base":{"produtos":{"itens":[1]}},"vendas":{"v1":{"a":1}}}') as carregou;
select pg_temp.falha($$select public.carregar_loja('{"base":{"produtos":{"itens":[2]}}}')$$);
insert into public.registros(colecao,id,dados) values('vendas','v1','{"a":2}') on conflict(colecao,id) do update set dados=excluded.dados;
update public.registros set dados='{"itens":[]}' where colecao='base'; select pg_temp.falha('delete from public.registros'); select pg_temp.falha('select * from privado.historico');
select colecao,id,dados,atualizado_por is not null as com_autor from public.registros order by 1;
set request.sub='00000000-0000-0000-0000-000000000002'; select count(*) as estranho_ve from public.registros;
reset role; select colecao,id,dados from privado.historico;
