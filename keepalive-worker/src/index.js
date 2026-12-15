/**
 * Mantém o Lookly acordado.
 *
 * - Render (plano grátis) dorme após 15 min sem acesso -> GET / a cada 10 min.
 * - Supabase (plano grátis) pausa o projeto após 7 dias sem atividade no banco ->
 *   a cada 3 h fazemos DUAS consultas reais ao Postgres, por caminhos independentes:
 *     1. pelo backend: GET /api/categories (o FastAPI faz SELECT na tabela categories);
 *     2. direto no Supabase: GET /rest/v1/categories (PostgREST, chave anon, liberado por RLS).
 *   Se o Render estiver fora, a consulta direta ainda mantém o banco ativo, e vice-versa.
 *
 * Abrir a URL do worker no navegador roda as verificações na hora e mostra o resultado
 * (sem expor chaves).
 */

const TIMEOUT_MS = 90_000; // o Render acordando pode levar ~1 min

async function chamar(nome, url, init = {}) {
  const inicio = Date.now();
  for (let tentativa = 1; tentativa <= 3; tentativa++) {
    try {
      const resp = await fetch(url, { ...init, signal: AbortSignal.timeout(TIMEOUT_MS) });
      const corpo = await resp.text();
      if (resp.ok) {
        return { nome, ok: true, status: resp.status, tentativa, ms: Date.now() - inicio, bytes: corpo.length };
      }
      console.warn(`${nome}: HTTP ${resp.status} (tentativa ${tentativa})`);
      if (tentativa === 3) return { nome, ok: false, status: resp.status, tentativa, ms: Date.now() - inicio };
    } catch (e) {
      console.warn(`${nome}: ${e} (tentativa ${tentativa})`);
      if (tentativa === 3) return { nome, ok: false, erro: String(e), tentativa, ms: Date.now() - inicio };
    }
    await new Promise((r) => setTimeout(r, 15_000));
  }
}

function acordarRender(env) {
  return chamar('render', `${env.BACKEND_URL}/`);
}

async function consultarBanco(env) {
  const tarefas = [chamar('banco_via_backend', `${env.BACKEND_URL}/api/categories`)];
  if (env.SUPABASE_URL && env.SUPABASE_ANON_KEY) {
    const base = env.SUPABASE_URL.replace(/\/+$/, '');
    tarefas.push(
      chamar('banco_direto_supabase', `${base}/rest/v1/categories?select=id&limit=1`, {
        headers: { apikey: env.SUPABASE_ANON_KEY, Authorization: `Bearer ${env.SUPABASE_ANON_KEY}` },
      }),
    );
  } else {
    tarefas.push(Promise.resolve({ nome: 'banco_direto_supabase', ok: false, erro: 'segredos SUPABASE_URL/SUPABASE_ANON_KEY não configurados' }));
  }
  return Promise.all(tarefas);
}

function registrar(resultados) {
  for (const r of resultados) {
    (r.ok ? console.log : console.error)(JSON.stringify(r));
  }
  return resultados;
}

export default {
  async scheduled(event, env, ctx) {
    if (event.cron === '0 */3 * * *') {
      ctx.waitUntil(consultarBanco(env).then(registrar));
    } else {
      ctx.waitUntil(acordarRender(env).then((r) => registrar([r])));
    }
  },

  async fetch(request, env) {
    const resultados = registrar([await acordarRender(env), ...(await consultarBanco(env))]);
    const tudoOk = resultados.every((r) => r.ok);
    return new Response(JSON.stringify({ tudoOk, quando: new Date().toISOString(), resultados }, null, 2), {
      status: tudoOk ? 200 : 502,
      headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
    });
  },
};
