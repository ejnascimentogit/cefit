-- 19/12/2026: pasta pública de fotos das peças. Qualquer pessoa vê a foto pelo endereço; só a equipe envia ou apaga.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('fotos', 'fotos', true, 2097152, array['image/jpeg', 'image/png', 'image/webp']);
create policy "equipe envia fotos" on storage.objects for insert to authenticated
  with check (bucket_id = 'fotos' and (select privado.na_equipe()));
create policy "equipe apaga fotos" on storage.objects for delete to authenticated
  using (bucket_id = 'fotos' and (select privado.na_equipe()));
