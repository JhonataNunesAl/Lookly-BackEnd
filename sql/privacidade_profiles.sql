-- Privacidade da tabela profiles (2026-12-15, auditoria LGPD).
-- Aplicado automaticamente na subida da API por core/schema_guard.py; este
-- arquivo é o registro (e serve para rodar à mão no SQL Editor do Supabase).
--
-- Problema: a chave pública do Supabase (que vai dentro do site e do app) lia
-- TODAS as colunas de `profiles` de todos os usuários ativos, inclusive
-- `full_name` e `birth_date`. RLS filtra linha, não coluna. O app não lê
-- `profiles` pelo Supabase (só pela API, que usa a conexão do servidor), então
-- tirar essas colunas do acesso público não quebra nenhuma tela.
--
-- Depois disto, anon/authenticated só leem o perfil público.

REVOKE SELECT ON public.profiles FROM anon, authenticated;
GRANT SELECT (id, username, avatar_url, bio, status, created_at, updated_at)
  ON public.profiles TO anon, authenticated;

-- Conferir (deve devolver false nas duas):
-- SELECT has_column_privilege('anon', 'public.profiles', 'birth_date', 'SELECT'),
--        has_column_privilege('anon', 'public.profiles', 'full_name', 'SELECT');
