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
    panel.style.cssText = "margin:12px 0;padding:12px;border:1px solid #9bb5cc;border-radius:12px;background:#f4f8fc;color:#18324a";
    panel.innerHTML = '<strong>Modelos de IA — OpenRouter</strong><div style="display:flex;gap:8px;align-items:center;margin:10px 0"><button type="button" id="rvtec-load-openrouter">Carregar modelos</button><label><input type="checkbox" id="rvtec-team-openrouter"> Comparar até 3 IAs</label></div><div id="rvtec-openrouter-status" role="status">Toque em “Carregar modelos”.</div><div id="rvtec-openrouter-models" style="display:grid;gap:7px;max-height:220px;overflow:auto;margin-top:8px"></div>';
    field.parentNode.insertBefore(panel, field);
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
      state.models = (data.data || []).slice(0, 50);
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
      status.textContent = "Catálogo carregado: " + state.models.length + " modelos.";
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
if "versionCode 162" not in gradle or "versionName '1.6.2'" not in gradle:
    raise SystemExit("Versão-base não é 1.6.2; interrompido para não sobrescrever outra versão.")
gradle = gradle.replace("versionCode 162", "versionCode 165", 1)
gradle = gradle.replace("versionName '1.6.2'", "versionName '1.6.5'", 1)
gradle_path.write_text(gradle, encoding="utf-8")
print("Patch RVTEC Android 1.6.5 OpenRouter aplicado.")
