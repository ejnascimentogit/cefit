\set ON_ERROR_STOP on
create role anon; create role authenticated; create schema auth; grant usage on schema auth to anon, authenticated;
create table auth.users(id uuid primary key, email text);
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.sub', true), '')::uuid $$;
alter default privileges in schema public grant all on tables to anon, authenticated;
create publication supabase_realtime;
\i banco/001_cefit.sql
\i banco/002_clientes.sql
\i banco/003_auditoria.sql
\i banco/004_catalogo.sql
insert into public.registros(colecao,id,dados) values
('base','produtos','{"itens":[{"id":"p1","desc":"Top preto","tam":"P","sec":"Feminina","preco":5000,"custo":2000,"ini":3},{"id":"p2","desc":"Top preto","tam":"M","sec":"Feminina","preco":5000,"custo":2000,"ini":1},{"id":"p3","desc":"Short","tam":"G","sec":"Masculina","preco":0,"custo":1,"ini":5},{"id":"p4","desc":"Meia","tam":"U","sec":"Acessórios","preco":900,"custo":1,"ini":2}]}'),
('base','vendas','{"itens":[{"id":"v1","cliente":"Ana","itens":[{"pid":"p1","q":2,"dev":1,"preco":5000,"custo":2000}]}]}'),
('base','movs','{"itens":[{"id":"m1","tipo":"saida","pid":"p2","q":1}]}'),
('produtos','p4','{"id":"p4","desc":"Meia","tam":"U","sec":"Acessórios","preco":900,"custo":1,"ini":2,"cat":false}'),
('produtos','p5','{"desc":"Legging","tam":"M","sec":"Feminina","preco":8000,"custo":3000,"ini":0,"foto":"p5-1.jpg"}'),
('movs','m2','{"tipo":"entrada","pid":"p5","q":4}'),
('vendas','v2','{"cliente":"Bia","cancelada":true,"itens":[{"pid":"p5","q":4,"preco":8000,"custo":3000}]}'),
('vendas','v3','{"cliente":"Cris","itens":[{"pid":"p5","q":1,"preco":8000,"custo":3000}]}');
set role anon;
select jsonb_pretty(public.catalogo());
select pg_temp_check from (select 1 pg_temp_check) x;
reset role; set role anon;
do $$ begin perform * from public.registros; raise exception 'anon leu registros'; exception when insufficient_privilege then raise notice 'ok: anon não lê registros'; end $$;
select count(*) as anon_ve_registros from public.registros;
