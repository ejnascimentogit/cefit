-- 19/12/2026: catálogo público e fotos das peças. Antes, cópia em privado.copia_20261219_*.
-- O catálogo só entrega nome, tamanho, seção, preço, foto e estoque das peças com estoque e preço.
-- Custo, fornecedor, clientes, vendas e dívidas não saem daqui.
create function public.catalogo() returns jsonb language sql stable security definer set search_path = ''
as $$
with bi as (
  select r.id c, e->>'id' id, e d from public.registros r, jsonb_array_elements(coalesce(r.dados->'itens', '[]'::jsonb)) e
   where r.colecao = 'base' and r.id in ('produtos', 'vendas', 'movs')
), todos as (
  select distinct on (c, id) c, id, d from (
    select colecao c, id, dados d, 1 o from public.registros where colecao in ('produtos', 'vendas', 'movs')
    union all select c, id, d, 2 from bi) x
  order by c, id, o
), vivos as (
  select * from todos where not coalesce((d->>'apagado')::boolean, false)
), mov as (
  select d->>'pid' pid, sum(case when d->>'tipo' = 'entrada' then (d->>'q')::numeric else -(d->>'q')::numeric end) q
    from vivos where c = 'movs' group by 1
), ven as (
  select i->>'pid' pid, sum((i->>'q')::numeric - coalesce((i->>'dev')::numeric, 0)) q
    from vivos, jsonb_array_elements(coalesce(d->'itens', '[]'::jsonb)) i
   where c = 'vendas' and not coalesce((d->>'cancelada')::boolean, false) group by 1
), p as (
  select v.id, v.d, coalesce((v.d->>'ini')::numeric, 0) + coalesce(m.q, 0) - coalesce(s.q, 0) est
    from vivos v left join mov m on m.pid = v.id left join ven s on s.pid = v.id
   where v.c = 'produtos'
)
select coalesce(jsonb_agg(jsonb_build_object('id', id, 'desc', d->>'desc', 'tam', d->>'tam', 'sec', d->>'sec',
         'preco', (d->>'preco')::numeric, 'foto', d->>'foto', 'est', est) order by d->>'desc', d->>'tam'), '[]'::jsonb)
  from p
 where est > 0 and coalesce((d->>'preco')::numeric, 0) > 0 and coalesce((d->>'cat')::boolean, true)
$$;
revoke all on function public.catalogo() from public;
grant execute on function public.catalogo() to anon, authenticated;
