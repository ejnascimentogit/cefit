-- 18/12/2026: histórico de tudo (quem fez, o quê, quando). Antes, cópia em privado.copia_20261218b_*.
-- Só quem tem papel 'dona' em public.equipe lê, pela função public.auditoria_ler. Ninguém altera nem apaga pela página.
create table privado.auditoria (
  n bigint generated always as identity primary key,
  quando timestamptz not null default clock_timestamp(),
  usuario uuid,
  nome text,
  acao text not null,
  colecao text not null,
  id text,
  antes jsonb,
  depois jsonb
);
create index auditoria_quando on privado.auditoria (quando desc);
alter table privado.auditoria enable row level security;

create function privado.eh_dona() returns boolean language sql stable security definer set search_path = ''
as $$ select exists (select 1 from public.equipe e where e.user_id = (select auth.uid()) and e.papel = 'dona') $$;

create function privado.registrar() returns trigger language plpgsql security definer set search_path = ''
as $$
declare a text;
begin
  if tg_op = 'INSERT' then a := 'inclusão';
  elsif new.dados is not distinct from old.dados then return null;
  elsif coalesce((new.dados->>'apagado')::boolean, false) and not coalesce((old.dados->>'apagado')::boolean, false) then a := 'exclusão';
  elsif coalesce((new.dados->>'cancelada')::boolean, false) and not coalesce((old.dados->>'cancelada')::boolean, false) then a := 'cancelamento';
  else a := 'alteração';
  end if;
  insert into privado.auditoria (usuario, nome, acao, colecao, id, antes, depois)
  values (auth.uid(), (select e.nome from public.equipe e where e.user_id = auth.uid()), a, new.colecao, new.id,
          case when tg_op = 'UPDATE' then old.dados end, new.dados);
  return null;
end $$;
create trigger registrar after insert or update on public.registros for each row execute function privado.registrar();

create function public.auditoria_ler(de date default null, ate date default null)
returns table (n bigint, quando timestamptz, nome text, acao text, colecao text, id text, antes jsonb, depois jsonb)
language plpgsql stable security definer set search_path = ''
as $$
begin
  if not privado.eh_dona() then raise exception 'só a dona da loja vê o histórico' using errcode = '42501'; end if;
  return query select a.n, a.quando, a.nome, a.acao, a.colecao, a.id, a.antes, a.depois from privado.auditoria a
   where (de is null or a.quando >= (de::timestamp at time zone 'America/Sao_Paulo'))
     and (ate is null or a.quando < ((ate + 1)::timestamp at time zone 'America/Sao_Paulo'))
   order by a.quando desc, a.n desc limit 3000;
end $$;

revoke all on function privado.eh_dona(), privado.registrar() from public;
grant execute on function privado.eh_dona() to authenticated;
revoke all on function public.auditoria_ler(date, date) from public, anon;
grant execute on function public.auditoria_ler(date, date) to authenticated;

-- o que já existia antes desta data entra como ponto de partida
insert into privado.auditoria (quando, usuario, nome, acao, colecao, id, antes, depois)
select h.trocado_em, h.trocado_por, e.nome, 'alteração (antes do histórico)', h.colecao, h.id, h.dados, null
  from privado.historico h left join public.equipe e on e.user_id = h.trocado_por;
insert into privado.auditoria (quando, usuario, nome, acao, colecao, id, antes, depois)
select r.atualizado_em, r.atualizado_por, e.nome, 'situação em 18/12/2026', r.colecao, r.id, null, case when r.colecao = 'base' then null else r.dados end
  from public.registros r left join public.equipe e on e.user_id = r.atualizado_por;
