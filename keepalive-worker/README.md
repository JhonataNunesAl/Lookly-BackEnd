# lookly-keepalive

Worker no Cloudflare (conta do Lookly) que mantém tudo acordado com horário exato:

| Quando | O quê | Por quê |
|---|---|---|
| a cada 10 min | `GET /` no backend do Render | o Render grátis dorme após 15 min |
| a cada 3 h | `GET /api/categories` no backend **e** `GET /rest/v1/categories` direto no Supabase | o Supabase grátis pausa o projeto após 7 dias sem uso do banco |

As duas consultas ao banco são independentes: se o Render cair, a direta segura o Supabase.

Os Cron Triggers do Cloudflare rodam no horário. O agendamento do GitHub Actions atrasa muito
(em dez/2026 o `keep-alive.yml` de 10 em 10 min rodava ~2 vezes por dia), por isso ele ficou só
como reserva.

## Publicar

```powershell
cd keepalive-worker
$env:CLOUDFLARE_API_TOKEN = Get-Content C:/Users/Jhonata/.lookly-cloudflare/token.txt
$env:XDG_CONFIG_HOME = "C:/Users/Jhonata/.lookly-cloudflare"
npx wrangler deploy
# uma vez: os mesmos valores de EXPO_PUBLIC_SUPABASE_URL e EXPO_PUBLIC_SUPABASE_ANON_KEY do app
npx wrangler secret put SUPABASE_URL
npx wrangler secret put SUPABASE_ANON_KEY
```

## Conferir

Abra `https://lookly-keepalive.<subdomínio>.workers.dev`: ele roda as verificações na hora e
mostra `"tudoOk": true`. Os logs de cada execução ficam em Workers > lookly-keepalive > Logs.
