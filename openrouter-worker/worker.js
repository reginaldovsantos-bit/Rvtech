const APP_ORIGIN = "https://reginaldovsantos-bit.github.io";

// Catálogo dinâmico: até 50 modelos gratuitos publicados no OpenRouter.
const MODEL_LIMIT = 50;
async function getRvtecModels(env) {
  const response = await fetch("https://openrouter.ai/api/v1/models", {
    headers: { Authorization: `Bearer ${env.OPENROUTER_API_KEY}`, "HTTP-Referer": APP_ORIGIN, "X-OpenRouter-Title": "RVTEC" }
  });
  if (!response.ok) throw new Error("Não foi possível carregar o catálogo OpenRouter (HTTP " + response.status + ").");
  const payload = await response.json();
  const models = Array.isArray(payload.data) ? payload.data : [];
  const free = models.filter(model => {
    const p = model.pricing || {};
    return typeof model.id === "string" && model.id.length > 0 &&
      Number(p.prompt) === 0 && Number(p.completion) === 0;
  });
  free.sort((a, b) => {
    const an = /^nvidia\//i.test(a.id) ? 0 : 1;
    const bn = /^nvidia\//i.test(b.id) ? 0 : 1;
    return an - bn || String(a.name || a.id).localeCompare(String(b.name || b.id));
  });
  return free.slice(0, MODEL_LIMIT).map(model => ({ id: model.id, name: model.name || model.id, context_length: model.context_length || null }));
}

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

  // Firebase Authentication é usado exclusivamente para confirmar a identidade do usuário.
  // Nenhuma leitura de perfil, função ou dado operacional é feita no banco de dados do app.
  const idToken = match[1];
  if (!env.FIREBASE_WEB_API_KEY) throw new Error("Firebase Authentication não configurado no Worker.");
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

  // A autenticação identifica a conta; o perfil do Firestore decide se ela pode usar a IA.
  // O ID token é reutilizado para que as regras Firestore permitam somente a leitura do próprio perfil.
  const projectId = env.FIREBASE_PROJECT_ID || "rvtech-cfd2e";
  const profileUrl = `https://firestore.googleapis.com/v1/projects/${encodeURIComponent(projectId)}/databases/(default)/documents/rvtec_users/${encodeURIComponent(user.localId)}`;
  const profileResponse = await fetch(profileUrl, {
    headers: { Authorization: `Bearer ${idToken}` }
  });
  if (!profileResponse.ok) {
    if (profileResponse.status === 404 || profileResponse.status === 403) {
      throw new Error("Perfil RVTEC inexistente ou sem permissão.");
    }
    throw new Error("Não foi possível validar o perfil RVTEC (HTTP " + profileResponse.status + ").");
  }
  const profileDocument = await profileResponse.json();
  const fields = profileDocument.fields || {};
  const active = fields.active && fields.active.booleanValue === true;
  const role = fields.role && fields.role.stringValue;
  const allowedRoles = new Set(["admin", "supervisor", "electrician"]);
  if (!active || !allowedRoles.has(role)) {
    throw new Error("Perfil RVTEC inativo ou sem permissão para usar a IA.");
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

async function callOpenRouterVision(prompt, imageDataUrl, env) {
  if (!/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(imageDataUrl)) {
    throw new Error("Formato de imagem inválido. Envie JPG, PNG ou WebP.");
  }
  if (imageDataUrl.length > 7_000_000) throw new Error("Imagem excede o limite de 5 MB.");
  const catalogResponse = await fetch("https://openrouter.ai/api/v1/models", {
    headers: { Authorization: `Bearer ${env.OPENROUTER_API_KEY}`, "HTTP-Referer": APP_ORIGIN, "X-OpenRouter-Title": "RVTEC" }
  });
  if (!catalogResponse.ok) throw new Error("Não foi possível consultar modelos com visão no OpenRouter.");
  const catalog = await catalogResponse.json();
  const visionModels = (Array.isArray(catalog.data) ? catalog.data : []).filter(model => {
    const pricing = model.pricing || {};
    const modalities = model.architecture && model.architecture.input_modalities;
    return typeof model.id === "string" && Array.isArray(modalities) && modalities.includes("image") &&
      Number(pricing.prompt) === 0 && Number(pricing.completion) === 0;
  });
  visionModels.sort((a,b) => {
    const preferred = id => /nemotron-3\.5-super-vl|qwen.*vl|llama.*vision/i.test(id) ? 0 : 1;
    return preferred(a.id)-preferred(b.id) || String(a.id).localeCompare(String(b.id));
  });
  if (!visionModels.length) throw new Error("Nenhum modelo gratuito com entrada de imagem está disponível no OpenRouter neste momento.");
  const model = visionModels[0].id;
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
        { role: "system", content: "Você é especialista em identificação visual de componentes de manutenção industrial. Use apenas evidências visíveis na imagem. Nunca invente fabricante, modelo, código, tensão, corrente ou equivalência. Separe dados legíveis de hipóteses e escreva NÃO IDENTIFICADO quando não houver confirmação. Responda em português brasileiro." },
        { role: "user", content: [
          { type: "text", text: String(prompt || "Identifique o componente e os dados visíveis.").slice(0, 6000) },
          { type: "image_url", image_url: { url: imageDataUrl } }
        ] }
      ],
      temperature: 0.1,
      max_tokens: 700
    })
  });
  const raw = await response.text();
  let data;
  try { data = raw ? JSON.parse(raw) : {}; }
  catch { throw new Error("Resposta inválida do OpenRouter Vision (HTTP " + response.status + ")."); }
  if (!response.ok) {
    const detail = data.error || {};
    throw new Error("OpenRouter Vision HTTP " + response.status + ": " + (detail.message || detail.code || "falha no provedor"));
  }
  const choice = data.choices && data.choices[0];
  const content = choice && choice.message && choice.message.content;
  const answer = Array.isArray(content) ? content.map(part => part.text || "").join("\\n") : String(content || "");
  if (!answer.trim()) throw new Error("O modelo visual não retornou uma resposta.");
  return { answer, model: data.model || model };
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
        firebaseWebApiKey: Boolean(env.FIREBASE_WEB_API_KEY)
      };
      const ready = configured.openRouter && configured.firebaseWebApiKey;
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
        const models = await getRvtecModels(env);
        return json({ data: models, count: models.length, limit: MODEL_LIMIT, source: "OpenRouter API" }, 200, cors);
      }

      if (url.pathname === "/vision" && request.method === "POST") {
        const body = await request.json();
        const prompt = String(body.prompt || "").trim().slice(0, 6000);
        const imageDataUrl = String(body.imageDataUrl || "");
        if (!imageDataUrl) return json({ error: "Envie uma foto para identificação." }, 400, cors);
        const result = await callOpenRouterVision(prompt, imageDataUrl, env);
        return json(result, 200, cors);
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
        const availableModels = await getRvtecModels(env);
        const allowedIds = new Set(availableModels.map(model => model.id));
        if (models.some(m => typeof m !== "string" || !allowedIds.has(m))) {
          return json({ error: "Modelo não disponível no catálogo gratuito atual do OpenRouter. Atualize a lista de modelos." }, 400, cors);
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
      const status = /Faça login|Sessão Firebase|Usuário RVTEC não autorizado/i.test(error.message) ? 401 : /permissão/i.test(error.message) ? 403 : 500;
      return json({ error: error.message || "Erro interno no serviço de IA." }, status, cors);
    }
  }
};
