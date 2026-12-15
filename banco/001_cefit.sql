-- Cefit: dados da loja, equipe e histórico. Só quem está em public.equipe lê ou grava.
create schema if not exists privado;
revoke all on schema privado from public;

create table public.equipe (
  user_id uuid primary key references auth.users (id) on delete cascade,
  nome text not null check (length(nome) between 1 and 60),
  papel text not null default 'vendedora' check (papel in ('dona', 'vendedora', 'suporte')),
  criado_em timestamptz not null default now()
);

create table public.registros (
  colecao text not null check (colecao in ('base', 'produtos', 'vendas', 'movs', 'pagamentos', 'despesas')),
  id text not null check (id ~ '^[A-Za-z0-9_-]{1,60}$'),
  dados jsonb not null check (jsonb_typeof(dados) = 'object' and pg_column_size(dados) < 1000000),
  atualizado_em timestamptz not null default now(),
  atualizado_por uuid,
  primary key (colecao, id)
);
create index registros_atualizado_em on public.registros (atualizado_em);

-- cada alteração guarda a versão anterior, para poder voltar
create table privado.historico (
  n bigint generated always as identity primary key,
  colecao text not null, id text not null, dados jsonb not null,
  valeu_desde timestamptz, gravado_por uuid, trocado_em timestamptz not null default now(), trocado_por uuid
);
alter table privado.historico enable row level security;

create function privado.na_equipe() returns boolean language sql stable security definer set search_path = ''
as $$ select exists (select 1 from public.equipe e where e.user_id = (select auth.uid())) $$;

create function privado.antes_de_gravar() returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  if tg_op = 'UPDATE' then
    if new.colecao <> old.colecao or new.id <> old.id then raise exception 'a chave não muda'; end if;
    if new.dados is distinct from old.dados then
      insert into privado.historico (colecao, id, dados, valeu_desde, gravado_por, trocado_por)
      values (old.colecao, old.id, old.dados, old.atualizado_em, old.atualizado_por, auth.uid());
    end if;
  end if;
  new.atualizado_em := clock_timestamp();
  new.atualizado_por := auth.uid();
  return new;
end $$;
create trigger antes_de_gravar before insert or update on public.registros
  for each row execute function privado.antes_de_gravar();

-- primeira carga da loja: tudo ou nada, e só com o banco vazio
create function public.carregar_loja(dados jsonb) returns integer language plpgsql security invoker set search_path = ''
as $$
declare total integer;
begin
  perform pg_advisory_xact_lock(20261215);
  if exists (select 1 from public.registros) then raise exception 'a loja já tem dados' using errcode = 'P0001'; end if;
  insert into public.registros (colecao, id, dados)
    select c.key, i.key, i.value from jsonb_each(carregar_loja.dados) c, jsonb_each(c.value) i;
  get diagnostics total = row_count;
  if total = 0 then raise exception 'nada para carregar'; end if;
  return total;
end $$;

alter table public.equipe enable row level security;
alter table public.registros enable row level security;
revoke all on public.equipe, public.registros from anon, authenticated;
revoke all on function public.carregar_loja(jsonb) from public, anon;
revoke all on all functions in schema privado from public;
grant usage on schema privado to authenticated;
grant execute on function privado.na_equipe() to authenticated;
grant execute on function public.carregar_loja(jsonb) to authenticated;
grant select on public.equipe to authenticated;
grant select, insert, update on public.registros to authenticated;

create policy "vê o próprio cadastro" on public.equipe for select to authenticated using (user_id = (select auth.uid()));
create policy "equipe lê" on public.registros for select to authenticated using ((select privado.na_equipe()));
create policy "equipe inclui" on public.registros for insert to authenticated with check ((select privado.na_equipe()));
create policy "equipe altera, menos a carga inicial" on public.registros for update to authenticated
  using ((select privado.na_equipe()) and colecao <> 'base') with check ((select privado.na_equipe()) and colecao <> 'base');

alter publication supabase_realtime add table public.registros;
