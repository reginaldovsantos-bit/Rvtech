from pathlib import Path
import re

path = Path("app/src/main/assets/index.html")
if not path.is_file():
    raise SystemExit("ERRO: assets/index.html não encontrado.")

html = path.read_text(encoding="utf-8")
old_intro = "Olá! Sou a IA RVTEC. Posso ajudar com falhas, inversores, motores e manutenção. O servidor seguro está preparado e ficará disponível após a publicação da função pelo administrador."
html = html.replace(old_intro, "Olá! Sou a IA RVTEC. Estou conectada ao serviço OpenRouter protegido por autenticação Firebase. Posso ajudar com falhas, inversores, motores e manutenção industrial.")
html = html.replace("Aguardando configuração segura do serviço de IA.", "Aguardando autenticação para conectar ao OpenRouter.")

# Remover o cliente antigo 1.8.5, que carregava antes da autenticação e podia deixar a tela presa.
html, removed = re.subn(r'<script id="rvtec-openrouter-native-185">.*?</script>', '', html, count=1, flags=re.S)
if removed != 1:
    raise SystemExit(f"ERRO: cliente OpenRouter legado 1.8.5 não encontrado unicamente (matches={removed}).")

# O seletor visível é preenchido diretamente pela lista autorizada entregue pelo Worker.
label = '<label for="aiQuestion">Sua pergunta</label>'
selector = '<label for="aiModelSelect">Modelo de IA</label><select id="aiModelSelect" aria-label="Modelo de IA"><option value="">Aguardando autenticação...</option></select><p id="aiModelStatus" class="muted" role="status">Aguardando autenticação Firebase...</p><label for="aiQuestion">Sua pergunta</label>'
if 'id="aiModelSelect"' not in html:
    if label not in html:
        raise SystemExit("ERRO: campo da pergunta não encontrado.")
    html = html.replace(label, selector, 1)

client = r"""
<script id="rvtec-openrouter-165-runtime">
(() => {
  "use strict";
  const WORKER = "https://rvtec-openrouter.reginaldovsantos.workers.dev";
  const $ = id => document.getElementById(id);
  const state = { models: [], loading: false, ready: false };
  const status = message => {
    const a = $("aiModelStatus"), b = $("aiStatus");
    if (a) a.textContent = message;
    if (b) b.textContent = message;
  };
  function currentUser() {
    try { return typeof cloudUser !== "undefined" ? cloudUser : null; }
    catch (_) { return null; }
  }
  async function request(path, options = {}) {
    const user = currentUser();
    if (!user || typeof user.getIdToken !== "function")
      throw new Error("Sessão Firebase ainda não está pronta. Aguarde o login.");
    const token = await user.getIdToken(true);
    const response = await fetch(WORKER + path, {
      ...options,
      headers: { ...(options.headers || {}), Authorization: "Bearer " + token }
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || ("Worker HTTP " + response.status));
    return data;
  }
  function populateModels(models) {
    const select = $("aiModelSelect");
    if (!select) throw new Error("Seletor de modelos não encontrado na tela.");
    select.replaceChildren();
    state.models = models;
    for (const model of models) {
      const option = document.createElement("option");
      option.value = model.id;
      option.textContent = model.name || model.id;
      select.appendChild(option);
    }
    if (!models.length) throw new Error("O Worker autenticado não retornou modelos autorizados.");
    select.value = models[0].id;
  }
  async function loadModels() {
    if (state.loading || state.ready) return;
    const user = currentUser();
    if (!user) {
      status("Aguardando autenticação Firebase. Faça login no RVTEC.");
      return;
    }
    state.loading = true;
    status("Autenticado. Consultando modelos autorizados no Cloudflare Worker...");
    try {
      const data = await request("/models");
      populateModels(Array.isArray(data.data) ? data.data : []);
      state.ready = true;
      status(state.models.length + " modelos OpenRouter carregados. IA pronta para consulta.");
    } catch (error) {
      status("Falha ao carregar modelos: " + (error.message || error));
      state.ready = false;
    } finally {
      state.loading = false;
    }
  }
  function waitForProfileAndLoad() {
    let attempts = 0;
    const check = () => {
      const user = currentUser();
      let profile = null;
      try { profile = typeof userProfile !== "undefined" ? userProfile : null; } catch (_) {}
      if (user && profile) { loadModels(); return; }
      if (!user) { status("Faça login no RVTEC para autenticar a IA."); return; }
      if (++attempts >= 60) {
        status("Login detectado, mas o perfil RVTEC não ficou pronto. Saia e entre novamente.");
        return;
      }
      setTimeout(check, 250);
    };
    check();
  }
  function contextSnapshot() {
    const out = {};
    try {
      if (typeof db !== "undefined" && db) {
        for (const key of ["machines", "stops", "orders", "diagnostics", "technicalMemory", "preventives"]) {
          out[key] = Array.isArray(db[key]) ? db[key].slice(0, 20) : [];
        }
        out.apontamentos = Array.isArray(db.orders)
          ? db.orders.filter(x => x.status === "Concluída").slice(0, 40)
          : [];
      }
    } catch (_) {}
    return out;
  }
  function appendAnswer(question, answer, model) {
    if (typeof rvtecAppendMessage === "function") {
      rvtecAppendMessage("Você", question);
      rvtecAppendMessage("IA RVTEC — " + model, answer);
      return;
    }
    const conversation = $("aiConversation");
    if (!conversation) { alert(answer); return; }
    for (const [name, value, cls] of [["Você", question, "rvtec-user-message"], ["IA RVTEC — " + model, answer, "rvtec-ai-message"]]) {
      const item = document.createElement("div");
      item.className = "item " + cls;
      const title = document.createElement("strong");
      title.textContent = name;
      const body = document.createElement("p");
      body.textContent = value;
      item.append(title, body);
      conversation.appendChild(item);
    }
  }
  async function ask() {
    const field = $("aiQuestion"), send = $("aiSendButton");
    const question = field && field.value.trim();
    if (!question) { status("Digite ou dite uma pergunta."); return; }
    if (!state.ready) {
      status("A lista de modelos ainda não foi carregada. Aguarde a autenticação.");
      await loadModels();
      if (!state.ready) return;
    }
    const select = $("aiModelSelect");
    const model = select && select.value;
    if (!model) { status("Selecione um modelo OpenRouter."); return; }
    if (!currentUser()) { status("Sessão expirada. Entre novamente no RVTEC."); return; }
    if (send) send.disabled = true;
    status("Enviando pergunta ao OpenRouter...");
    try {
      const data = await request("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, context: contextSnapshot(), mode: "single", model })
      });
      const answer = String(data.answer || "").trim();
      if (!answer) throw new Error("O Worker não retornou uma resposta.");
      appendAnswer(question, answer, data.model || model);
      field.value = "";
      status("Resposta recebida do OpenRouter. Modelo: " + (data.model || model));
      if (typeof rvtecSpeak === "function" && $("aiVoiceButton")?.textContent?.includes("ligada")) {
        try { rvtecSpeak(answer); } catch (_) {}
      }
    } catch (error) {
      status("Erro na consulta OpenRouter: " + (error.message || error));
    } finally {
      if (send) send.disabled = false;
    }
  }
  window.rvtecAskAI = ask;
  function install() {
    const send = $("aiSendButton");
    if (send && !send.dataset.rvtecOpenrouter165Bound) {
      send.dataset.rvtecOpenrouter165Bound = "1";
      send.addEventListener("click", event => {
        event.preventDefault();
        event.stopImmediatePropagation();
        ask();
      }, true);
    }
    const select = $("aiModelSelect");
    if (select && !select.dataset.rvtecOpenrouterChange) {
      select.dataset.rvtecOpenrouterChange = "1";
      select.addEventListener("change", () => status("Modelo selecionado: " + select.value));
    }
    if (currentUser() && !state.ready) loadModels();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", install, { once: true });
  else install();
  try {
    if (typeof rvtecAuth !== "undefined" && rvtecAuth && typeof rvtecAuth.onAuthStateChanged === "function") {
      rvtecAuth.onAuthStateChanged(user => {
        state.ready = false;
        state.models = [];
        if (user) waitForProfileAndLoad();
        else status("Faça login no RVTEC para autenticar a IA.");
      });
    } else {
      status("Autenticação Firebase não inicializada. Reabra o RVTEC após entrar.");
    }
  } catch (error) {
    status("Não foi possível observar o login Firebase: " + (error.message || error));
  }
  install();
})();
</script>
"""
if 'id="rvtec-openrouter-165-runtime"' in html:
    raise SystemExit("ERRO: runtime 1.6.5 já está inserido; não duplicar.")
pos = html.rfind("</body>")
if pos < 0:
    raise SystemExit("ERRO: fechamento body não encontrado.")
html = html[:pos] + client + "\n" + html[pos:]

# Remove stale text and fail closed if any Gemini provider/fallback remains.
if "servidor seguro está preparado e ficará disponível após a publicação" in html:
    raise SystemExit("ERRO: mensagem antiga de servidor pendente permaneceu.")
if re.search(r"google/gemini-hydrogen-latest|Firebase AI Logic|rvtecGemini", html, re.I):
    raise SystemExit("ERRO: dependência Gemini/Firebase AI Logic ainda aparece no HTML.")
if 'id="rvtec-openrouter-165-runtime"' not in html or 'onAuthStateChanged' not in html:
    raise SystemExit("ERRO: runtime OpenRouter com sincronização de autenticação não confirmado.")

path.write_text(html, encoding="utf-8")
print("OK: runtime OpenRouter 1.6.5 restaurado com carregamento após autenticação Firebase.")
