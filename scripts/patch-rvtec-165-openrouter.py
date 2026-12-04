from pathlib import Path
import re

root = Path("RVTEC_Android")
html_path = root / "app/src/main/assets/index.html"
gradle_path = root / "app/build.gradle"
if not html_path.is_file() or not gradle_path.is_file():
    raise SystemExit("Projeto Android 1.6.2 incompleto: assets/index.html ou app/build.gradle ausente.")

html = html_path.read_text(encoding="utf-8")
for element_id in ("aiQuestion", "aiSendButton", "aiStatus"):
    if f'id="{element_id}"' not in html and f"id='{element_id}'" not in html:
        raise SystemExit(f"Tela IA incompatível: elemento #{element_id} não encontrado.")

if "rvtec-openrouter-native-165" in html:
    raise SystemExit("Patch OpenRouter 1.6.5 já aplicado; não duplicar.")

worker_url = "https://rvtec-openrouter.reginaldovsantos.workers.dev"
client = r"""
<script id="rvtec-openrouter-native-165">
(() => {
  const WORKER = "__WORKER__";
  const $ = id => document.getElementById(id);
  const state = { models: [], loading: false };
  function installVisualStyle() {
    if ($("rvtec-openrouter-visual-style")) return;
    const style = document.createElement("style");
    style.id = "rvtec-openrouter-visual-style";
    style.textContent = `
      #iaRvtec { width:100%; max-width:900px; margin:0 auto; min-width:0; }
      #iaRvtec .rvtec-ai-shell { display:flex !important; flex-direction:column !important; align-items:stretch !important; gap:14px !important; overflow:visible !important; }
      #iaRvtec .rvtec-ai-shell > p { position:static !important; display:block !important; margin:0 !important; line-height:1.5 !important; }
      #iaRvtec .rvtec-ai-shell > .actions:first-child { position:static !important; display:flex !important; flex-wrap:wrap !important; align-items:center !important; gap:12px !important; margin:0 !important; }
      #aiConversation { position:static !important; display:flex !important; flex-direction:column !important; gap:14px !important; width:100%; padding:8px 0 18px; margin:0 !important; max-height:42vh; overflow-y:auto; }
      #aiConversation .item { position:static !important; width:fit-content; max-width:min(88%,680px); padding:14px 16px; margin:0 !important; border:1px solid #d8e1ea; border-radius:18px; background:#fff; box-shadow:0 5px 18px rgba(16,40,63,.07); }
      #aiConversation .item h3 { color:#17334d; font-size:14px; margin:0 0 7px; }
      #aiConversation .item .muted { color:#33485b; font-size:15px; line-height:1.55; white-space:pre-wrap; overflow-wrap:anywhere; }
      #aiConversation .item.rvtec-user-message { align-self:flex-end; background:#1769d2; border-color:#1769d2; color:#fff; border-bottom-right-radius:5px; }
      #aiConversation .item.rvtec-user-message h3, #aiConversation .item.rvtec-user-message .muted { color:#fff !important; }
      #aiConversation .item.rvtec-ai-message { align-self:flex-start; border-bottom-left-radius:5px; }
      #rvtec-openrouter-native-picker { display:block !important; position:static !important; inset:auto !important; width:100% !important; max-width:100% !important; min-width:0 !important; box-sizing:border-box !important; margin:0 !important; padding:16px !important; border:1px solid #cbd9e7 !important; border-radius:18px !important; background:#f5f8fc !important; box-shadow:0 4px 16px rgba(16,40,63,.05); overflow:visible !important; }
      #rvtec-openrouter-native-picker > strong { display:block; font-size:18px; margin:0 0 12px; color:#17334d; line-height:1.4; }
      #rvtec-openrouter-native-picker > div:first-of-type { display:flex; position:static !important; flex-wrap:wrap; align-items:center; gap:10px; }
      #rvtec-load-openrouter { border:0; border-radius:12px; padding:10px 16px; background:#1769b0; color:#fff; font-weight:700; min-height:44px; }
      #rvtec-openrouter-native-picker label:has(#rvtec-team-openrouter) { display:flex; position:static !important; align-items:center; gap:8px; font-weight:650; color:#33485b; margin:0; }
      #rvtec-openrouter-status { display:block; position:static !important; color:#526579; font-size:14px; margin:10px 0; line-height:1.45; }
      #rvtec-openrouter-models { display:grid !important; position:static !important; grid-template-columns:1fr; gap:9px !important; max-height:280px !important; overflow-y:auto !important; width:100%; margin-top:10px; }
      #rvtec-openrouter-models label { display:flex !important; position:static !important; align-items:flex-start; gap:10px !important; padding:11px 12px; margin:0 !important; border:1px solid #d4dfeb; border-radius:12px; background:#fff; font-size:14px !important; line-height:1.45; overflow-wrap:anywhere; }
      #rvtec-openrouter-models input { flex:0 0 auto; width:auto !important; margin:3px 0 0 !important; accent-color:#1769d2; }
      #iaRvtec .rvtec-ai-composer { display:flex !important; position:static !important; flex-direction:column !important; gap:10px !important; width:100% !important; margin:0 !important; padding:0 !important; background:transparent !important; }
      #iaRvtec .rvtec-ai-composer label { display:block !important; position:static !important; margin:0 !important; line-height:1.4; }
      #aiQuestion { display:block !important; position:static !important; width:100% !important; min-height:112px; margin:0 !important; border:1px solid #cbd7e2; border-radius:16px; padding:14px 16px; font-size:16px; line-height:1.5; background:#fff; box-sizing:border-box; }
      #iaRvtec .rvtec-ai-composer .actions { display:flex !important; position:static !important; flex-wrap:wrap; gap:8px; margin:0 !important; }
      #aiSendButton { border-radius:14px; min-height:48px; padding:11px 20px; background:#145dcc; box-shadow:0 5px 14px rgba(20,93,204,.18); }
      #aiStatus { display:block; position:static !important; margin:0 !important; padding:7px 2px; min-height:22px; }
      @media(max-width:520px) {
        #iaRvtec .rvtec-ai-shell { padding:14px !important; gap:14px !important; }
        #aiConversation .item { max-width:94%; }
        #rvtec-openrouter-models { grid-template-columns:1fr; max-height:280px !important; }
        #rvtec-openrouter-native-picker { padding:13px !important; }
        #iaRvtec .rvtec-ai-composer .actions button { flex:1 1 auto; min-width:120px; }
      }`;
    document.head.appendChild(style);
  }
  function styleConversationMessages() {
    const box = $("aiConversation");
    if (!box || box.dataset.rvtecVisualMessages) return;
    box.dataset.rvtecVisualMessages = "1";
    const original = window.rvtecAppendMessage;
    window.rvtecAppendMessage = function(who, message) {
      const item = document.createElement("div");
      const isUser = String(who).toLowerCase().includes("voc");
      item.className = "item " + (isUser ? "rvtec-user-message" : "rvtec-ai-message");
      const inner = document.createElement("div");
      const title = document.createElement("h3");
      title.textContent = who;
      const body = document.createElement("div");
      body.className = "muted";
      body.textContent = message;
      inner.append(title, body);
      item.append(inner);
      box.append(item);
      item.scrollIntoView({behavior:"smooth",block:"nearest"});
    };
    box.querySelectorAll(".item").forEach((item, index) => {
      if (index === 0) item.classList.add("rvtec-ai-message");
    });
  }
  function authUser() {
    try { return typeof cloudUser !== "undefined" ? cloudUser : null; }
    catch (_) { return null; }
  }
  function addPicker() {
    if ($("rvtec-openrouter-native-picker")) return;
    const field = $("aiQuestion");
    if (!field || !field.parentNode) return;
    const panel = document.createElement("section");
    panel.id = "rvtec-openrouter-native-picker";
    panel.style.cssText = "margin:12px 0;padding:16px;border:1px solid #cbd9e7;border-radius:18px;background:#f5f8fc;color:#18324a";
    panel.innerHTML = '<strong>Modelos de IA — OpenRouter</strong><div style="display:flex;gap:8px;align-items:center;margin:10px 0"><button type="button" id="rvtec-load-openrouter">Carregar modelos</button><label><input type="checkbox" id="rvtec-team-openrouter"> Comparar até 3 IAs</label></div><div id="rvtec-openrouter-status" role="status">Catálogo de modelos pronto para carregar.</div><div id="rvtec-openrouter-models" style="display:grid;gap:9px;max-height:190px;overflow:auto;margin-top:8px"></div>';
    const composer = field.closest(".rvtec-ai-composer");
    const shell = field.closest(".rvtec-ai-shell");
    if (composer && shell) shell.insertBefore(panel, composer);
    else field.parentNode.insertBefore(panel, field);
    $("rvtec-load-openrouter").addEventListener("click", loadModels);
  }
  async function request(path, options={}) {
    const user = authUser();
    if (!user || typeof user.getIdToken !== "function") throw new Error("Entre no RVTEC novamente para autenticar a IA.");
    const token = await user.getIdToken(true);
    const response = await fetch(WORKER + path, {
      ...options,
      headers: {...(options.headers || {}), Authorization:"Bearer " + token}
    });
    let data = {};
    try { data = await response.json(); } catch (_) {}
    if (!response.ok) throw new Error(data.error || ("Worker HTTP " + response.status));
    return data;
  }
  async function loadModels() {
    if (state.loading) return;
    state.loading = true;
    addPicker();
    const status = $("rvtec-openrouter-status");
    const button = $("rvtec-load-openrouter");
    button.disabled = true;
    status.textContent = "Validando login e carregando catálogo...";
    try {
      const data = await request("/models");
        const available = data.data || [];
      const preferred = [
        "nvidia/nemotron-3-ultra-550b-a55b:free",
        "google/gemma-4-31b-it:free",
        "nvidia/nemotron-3.5-super-vl:free"
      ];
      state.models = preferred.map(id => available.find(model => model.id === id)).filter(Boolean);
      if (state.models.length !== 3) state.models = available.slice(0, 3);
      // Gemini Hydrogen é uma opção adicional via alias oficial do OpenRouter.
      // É um modelo pago; permanece desmarcado por padrão para evitar uso acidental.
      const geminiId = "~google/gemini-hydrogen-latest";
      if (!state.models.some(model => model.id === geminiId)) {
        state.models.push({
          id: geminiId,
          name: "Google Gemini Hydrogen (PAGO — pode gerar cobrança)"
        });
      }
      const list = $("rvtec-openrouter-models");
      list.replaceChildren();
      state.models.forEach((model, index) => {
        const label = document.createElement("label");
        label.style.cssText = "display:flex;gap:8px;align-items:flex-start;font-size:14px";
        const input = document.createElement("input");
        input.type = "checkbox";
        input.name = "rvtec-openrouter-model";
        input.value = model.id;
        input.checked = index === 0;
        input.addEventListener("change", () => {
          const selected = [...list.querySelectorAll("input:checked")];
          if (selected.length > 3) { input.checked = false; status.textContent = "Selecione no máximo 3 modelos."; }
        });
        const name = document.createElement("span");
        name.textContent = (model.name || model.id) + " — " + model.id;
        label.append(input, name);
        list.appendChild(label);
      });
      status.textContent = "Catálogo carregado: 3 modelos gratuitos + Gemini pago (opcional).";
    } catch (error) {
      status.textContent = "Falha OpenRouter: " + (error.message || error);
    } finally {
      state.loading = false;
      button.disabled = false;
    }
  }
  async function ask() {
    const field = $("aiQuestion");
    const status = $("aiStatus") || $("rvtec-openrouter-status");
    const send = $("aiSendButton");
    if (!field || !field.value.trim()) { if (status) status.textContent = "Digite uma pergunta."; return; }
    const picker = $("rvtec-openrouter-models");
    const selected = picker ? [...picker.querySelectorAll("input:checked")].map(x => x.value).slice(0,3) : [];
    const team = !!($("rvtec-team-openrouter") && $("rvtec-team-openrouter").checked);
    if (!selected.length) { if (status) status.textContent = "Carregue os modelos e selecione uma IA."; return; }
    if (team && selected.length < 2) { if (status) status.textContent = "Selecione pelo menos 2 modelos para comparar."; return; }
    const question = field.value.trim();
    if (send) send.disabled = true;
    if (status) status.textContent = "Consultando OpenRouter...";
    try {
      let context = {};
      try {
        if (typeof db !== "undefined" && db) {
          for (const key of ["machines","stops","orders","diagnostics","technicalMemory","preventives"]) {
            context[key] = Array.isArray(db[key]) ? db[key].slice(0,20) : [];
          }
        }
      } catch (_) {}
      const data = await request("/chat", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify(team
          ? {question,context,mode:"team",models:selected}
          : {question,context,mode:"single",model:selected[0]})
      });
      const answer = String(data.answer || "");
      if (!answer.trim()) throw new Error("O OpenRouter não retornou resposta.");
      if (typeof rvtecAppendMessage === "function") rvtecAppendMessage("IA RVTEC — OpenRouter", answer);
      else {
        const output = document.createElement("div");
        output.className = "item";
        output.innerHTML = "<strong>IA RVTEC — OpenRouter</strong>";
        const body = document.createElement("p");
        body.textContent = answer;
        output.appendChild(body);
        const conversation = $("aiConversation") || $("aiMessages") || $("chatMessages");
        if (conversation) conversation.appendChild(output);
        else alert(answer);
      }
      if (status) status.textContent = "Resposta recebida pelo OpenRouter.";
      field.value = "";
    } catch (error) {
      if (status) status.textContent = "Erro OpenRouter: " + (error.message || error);
    } finally {
      if (send) send.disabled = false;
    }
  }
  function install() {
    addPicker();
    const send = $("aiSendButton");
    if (send && !send.dataset.rvtecOpenrouterBound) {
      send.dataset.rvtecOpenrouterBound = "1";
      send.addEventListener("click", event => {
        event.preventDefault();
        event.stopImmediatePropagation();
        ask();
      }, true);
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", install, {once:true});
  else install();
  const observer = new MutationObserver(install);
  observer.observe(document.documentElement, {childList:true,subtree:true});
})();
</script>
""".replace("__WORKER__", worker_url)

html = html.replace("</body>", client + "\n</body>", 1)
html_path.write_text(html, encoding="utf-8")

gradle = gradle_path.read_text(encoding="utf-8")
if "versionCode 161" not in gradle or "versionName '1.6.2'" not in gradle:
    raise SystemExit("Versão-base não é 1.6.2; interrompido para não sobrescrever outra versão.")
gradle = gradle.replace("versionCode 161", "versionCode 165", 1)
gradle = gradle.replace("versionName '1.6.2'", "versionName '1.6.5'", 1)
gradle_path.write_text(gradle, encoding="utf-8")
print("Patch RVTEC Android 1.6.5 OpenRouter aplicado.")
