const APP_ORIGIN = "https://reginaldovsantos-bit.github.io";

// Três modelos gratuitos selecionados para diagnóstico, análise técnica e visão.
const RVTEC_MODELS = [
  { id: "nvidia/nemotron-3-ultra-550b-a55b:free", name: "NVIDIA Nemotron 3 Ultra (gratuito, principal)" },
  { id: "~google/gemini-hydrogen-latest", name: "Google Gemini Hydrogen Latest (pago por uso)" },
  { id: "nvidia/nemotron-3.5-super-vl:free", name: "NVIDIA Nemotron 3.5 Super VL (gratuito, visão)" }
];
const RVTEC_MODEL_IDS = new Set(RVTEC_MODELS.map(model => model.id));

function json(data, status, cors) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...cors }
  });
}

function corsHeaders(origin, env) {
  const allowed = (env.ALLOWED_ORIGINS || APP_ORIGIN).split(",").map(x => x.trim());
  // Android WebView carregando assets locais envia Origin: null; o Worker exige Firebase ID token.
  if (origin === "null") allowed.push("null");
  if (!allowed.includes(origin)) return null;
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Authorization, Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}

async function verifyRvtecUser(request, env) {
  const auth = request.headers.get("Authorization") || "";
  const match = auth.match(/^Bearer\s+(.+)$/i);
  if (!match) throw new Error("Faça login no RVTEC para usar a IA.");

  // Firebase Authentication valida a identidade; Firestore valida o perfil e a função.
  const idToken = match[1];
  const lookupUrl = `https://identitytoolkit.googleapis.com/v1/accounts:lookup?key=${env.FIREBASE_WEB_API_KEY}`;
  const lookup = await fetch(lookupUrl, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ idToken })
  });
  if (!lookup.ok) throw new Error("Sessão Firebase inválida ou expirada.");
  const account = await lookup.json();
  const user = account.users && account.users[0];
  if (!user || user.disabled) throw new Error("Usuário RVTEC não autorizado.");

  // Autenticação confirma identidade; autorização confirma perfil ativo no RVTEC.
  if (!env.FIREBASE_PROJECT_ID) throw new Error("Projeto Firebase não configurado no Worker.");
  const profileUrl = `https://firestore.googleapis.com/v1/projects/${env.FIREBASE_PROJECT_ID}/databases/(default)/documents/rvtec_users/${encodeURIComponent(user.localId)}`;
  const profileResponse = await fetch(profileUrl, {
    headers: { Authorization: `Bearer ${idToken}` }
  });
  if (profileResponse.status === 404) throw new Error("Perfil RVTEC não cadastrado.");
  if (!profileResponse.ok) throw new Error("Não foi possível validar o perfil no RVTEC.");
  const profileDoc = await profileResponse.json();
  const fields = profileDoc.fields || {};
  const role = fields.role && fields.role.stringValue;
  const active = fields.active && fields.active.booleanValue;
  if (active !== true || !["admin", "supervisor", "electrician"].includes(role)) {
    throw new Error("Seu perfil não tem permissão para usar a IA RVTEC.");
  }
  return { uid: user.localId, role };
}

function safeContext(context) {
  const allowed = ["machines", "stops", "orders", "diagnostics", "technicalMemory", "preventives", "apontamentos"];
  const out = {};
  for (const key of allowed) {
    const value = context && context[key];
    out[key] = Array.isArray(value) ? value.slice(0, key === "technicalMemory" || key === "apontamentos" ? 40 : 15) : [];
  }
  return out;
}

async function callOpenRouter(model, question, context, env) {
  const system = "Você é a RVTEC OpenRouter Nativo, especialista em manutenção elétrica, eletromecânica e automação industrial, com foco em extrusão de filme plástico. Responda em português brasileiro, de forma direta e técnica, normalmente em 3 a 6 frases e no máximo 120 palavras. Comece pela conclusão ou ação mais importante. Use no máximo 3 tópicos curtos; evite introduções, repetições, tabelas e explicações longas. Só detalhe etapas quando forem necessárias para executar o diagnóstico com segurança. Diferencie fato confirmado de hipótese. Se faltarem dados, peça apenas a medição ou informação essencial; nunca invente valores, códigos, parâmetros ou resultados. Não trate registros vagos/incompletos como soluções comprovadas. Em intervenções elétricas, exija bloqueio, etiquetagem e confirmação de ausência de tensão; nunca recomende trabalho energizado.";
  const user = "Pergunta do técnico:\n" + question + "\n\nContexto operacional autorizado do RVTEC:\n" + JSON.stringify(context);
  const response = await fetch("https://openrouter.ai/api/v1/chat/completions", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.OPENROUTER_API_KEY}`,
      "Content-Type": "application/json",
      "HTTP-Referer": APP_ORIGIN,
      "X-OpenRouter-Title": "RVTEC"
    },
    body: JSON.stringify({
      model,
      messages: [
        { role: "system", content: system },
        { role: "user", content: user }
      ],
      temperature: 0.2,
      // Evita que o raciocínio interno consuma todo o limite de resposta.
      reasoning: { enabled: false },
      max_tokens: 350
    })
  });
  const raw = await response.text();
  let data;
  try {
    data = raw ? JSON.parse(raw) : {};
  } catch {
    throw new Error("OpenRouter HTTP " + response.status + ": resposta não JSON (" + raw.slice(0, 300) + ").");
  }
  if (!response.ok) {
    const detail = data && data.error ? data.error : {};
    const message = detail.message || detail.code || ("HTTP " + response.status);
    const code = detail.code ? "; código " + detail.code : "";
    const type = detail.metadata && detail.metadata.raw ? "; detalhe: " + String(detail.metadata.raw).slice(0, 400) : "";
    throw new Error("OpenRouter HTTP " + response.status + ": " + message + code + type);
  }
  const choice = data.choices && data.choices[0];
  const content = choice && choice.message && choice.message.content;
  const answer = Array.isArray(content) ? content.map(x => x.text || "").join("\n") : String(content || "");
  if (!answer.trim()) {
    const finish = choice && choice.finish_reason ? choice.finish_reason : "não informado";
    const reason = choice && choice.native_finish_reason ? "; native_finish_reason=" + choice.native_finish_reason : "";
    const provider = data.provider ? "; provedor: " + data.provider : "";
    throw new Error("Resposta vazia; finish_reason=" + finish + reason + provider);
  }
  return { model: data.model || model, answer, usage: data.usage || null, provider: data.provider || null, finish_reason: choice.finish_reason || null };
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const url = new URL(request.url);

    // Health check público: permite teste direto pelo navegador ou curl sem Origin.
    if (url.pathname === "/health" && request.method === "GET") {
      const healthCors = origin ? corsHeaders(origin, env) : {};
      if (origin && !healthCors) return json({ error: "Origem não autorizada." }, 403, {});
      const configured = {
        openRouter: Boolean(env.OPENROUTER_API_KEY),
        firebaseWebApiKey: Boolean(env.FIREBASE_WEB_API_KEY),
        firebaseProjectId: Boolean(env.FIREBASE_PROJECT_ID)
      };
      const ready = configured.openRouter && configured.firebaseWebApiKey && configured.firebaseProjectId;
      return json({ ok: true, ready, configured, service: "RVTEC OpenRouter" }, ready ? 200 : 503, healthCors);
    }

    const cors = corsHeaders(origin, env);
    if (!cors) return json({ error: "Origem não autorizada." }, 403, {});
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (!env.OPENROUTER_API_KEY || !env.FIREBASE_WEB_API_KEY) {
      return json({ error: "Configure os secrets e variáveis do Worker antes de usar." }, 503, cors);
    }

    try {
      await verifyRvtecUser(request, env);

      if (url.pathname === "/models" && request.method === "GET") {
        const response = await fetch("https://openrouter.ai/api/v1/models", {
          headers: { Authorization: `Bearer ${env.OPENROUTER_API_KEY}` }
        });
        const data = await response.json();
        if (!response.ok) return json({ error: "Não foi possível carregar os modelos." }, response.status, cors);
        const catalog = new Map((data.data || []).map(m => [m.id, m]));
        const models = RVTEC_MODELS.map(model => {
          const found = catalog.get(model.id);
          return {
            id: model.id,
            name: model.name,
            context_length: found && found.context_length || null
          };
        });
        return json({ data: models }, 200, cors);
      }

      if (url.pathname === "/chat" && request.method === "POST") {
        const body = await request.json();
        const question = String(body.question || "").trim().slice(0, 6000);
        if (!question) return json({ error: "Digite uma pergunta." }, 400, cors);
        const context = safeContext(body.context);
        const mode = body.mode === "team" ? "team" : "single";
        let models;
        if (mode === "team") {
          models = Array.isArray(body.models) ? body.models.slice(0, 3) : [];
          if (models.length < 2) return json({ error: "Selecione pelo menos duas IAs para a análise em equipe." }, 400, cors);
        } else {
          models = [String(body.model || "nvidia/nemotron-3-ultra-550b-a55b:free").trim()];
        }
        if (models.some(m => typeof m !== "string" || !RVTEC_MODEL_IDS.has(m))) {
          return json({ error: "Modelo não autorizado. Atualize a lista de modelos do RVTEC." }, 400, cors);
        }
        // Execução sequencial para evitar excesso de requisições simultâneas no plano gratuito.
        const results = [];
        for (const model of models) {
          try {
            results.push(await callOpenRouter(model, question, context, env));
          } catch (error) {
            results.push({ model, error: error.message });
          }
        }
        if (results.every(r => r.error)) return json({ error: results.map(r => r.error).join(" | ") }, 502, cors);
        const answer = mode === "team"
          ? results.map((r, i) => `ANÁLISE ${i + 1} — ${r.model}\n${r.error ? "Falha: " + r.error : r.answer}`).join("\n\n--------------------\n\n")
          : results[0].answer;
        return json({ answer, results }, 200, cors);
      }
      return json({ error: "Rota não encontrada." }, 404, cors);
    } catch (error) {
      const status = /Faça login|Sessão Firebase|Perfil RVTEC não cadastrado|Usuário RVTEC não autorizado/i.test(error.message) ? 401 : /permissão/i.test(error.message) ? 403 : 500;
      return json({ error: error.message || "Erro interno no serviço de IA." }, status, cors);
    }
  }
};
