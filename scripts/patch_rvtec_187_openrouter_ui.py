#!/usr/bin/env python3
"""Apply the RVTEC 1.8.7 OpenRouter-only conversation UI corrections. Fail closed on drift."""
from pathlib import Path
import sys

def patch(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    original = html

    replacements = {
        "<title>RVTEC 1.8.5</title>": "<title>RVTEC 1.8.7</title>",
        "Selecione um modelo para usar OpenRouter. Sem seleção, o envio usa Gemini nativo.":
            "A conversa técnica usa OpenRouter. Selecione um dos modelos disponíveis; a identificação de peças por foto continua usando Gemini.",
        "// Assistente IA RVTEC: chamada direta via Firebase AI Logic + Gemini Developer API.":
            "// Conversa técnica RVTEC via OpenRouter. Gemini nativo permanece apenas nos recursos específicos de imagem.",
        "$('aiStatus').textContent='Consultando Gemini…';":
            "$('aiStatus').textContent='Preparando consulta OpenRouter…';",
        "throw new Error('O Gemini não retornou resposta.');":
            "throw new Error('A IA não retornou resposta.');",
        "$('aiStatus').textContent='Resposta recebida pelo Gemini.';":
            "$('aiStatus').textContent='Resposta recebida pela IA.';",
    }
    for old, new in replacements.items():
        if old not in html:
            raise SystemExit(f"ERRO: trecho obrigatório não encontrado em {path}: {old[:100]}")
        html = html.replace(old, new)

    # The capture-phase OpenRouter handler owns the chat send button. This guard
    # prevents the legacy Gemini chat function from becoming a silent fallback
    # if the OpenRouter handler is not installed. Photo identification is untouched.
    start = "async function rvtecAskAI(){"
    end = "\n\nlet rvtecSelectedPhoto="
    a = html.find(start)
    b = html.find(end, a)
    if a < 0 or b < 0:
        raise SystemExit("ERRO: não foi possível localizar o limite da função rvtecAskAI.")
    html = html[:a] + """async function rvtecAskAI(){
 const status=$('aiStatus');
 if(status)status.textContent='A conversa técnica utiliza OpenRouter. Aguarde o carregamento dos modelos e envie novamente.';
}""" + html[b:]

    # Add a real model selector to the Android production HTML.
    label = '<label for="aiQuestion">Sua pergunta</label><textarea id="aiQuestion"'
    selector = '<label for="aiModelSelect">Modelo de IA</label><select id="aiModelSelect" aria-label="Selecionar modelo de IA"><option value="">Carregando modelos...</option></select><p id="aiModelStatus" class="muted">Carregando modelos OpenRouter...</p>' + label
    if label not in html:
        raise SystemExit("ERRO: campo de pergunta da IA não encontrado para inserir seletor.")
    html = html.replace(label, selector, 1)

    # Replace the fixed openrouter/auto request with authenticated model loading
    # and the exact selected model. Keep the API key exclusively in Cloudflare.
    marker = "const RVTEC_OPENROUTER_URL='https://rvtec-openrouter.reginaldovsantos.workers.dev';"
    start = html.find(marker)
    if start < 0:
        raise SystemExit("ERRO: URL do Worker OpenRouter não encontrada.")
    fn_start = html.find("async function rvtecOpenRouterGenerate", start)
    if fn_start < 0:
        raise SystemExit("ERRO: função de chamada OpenRouter não encontrada.")
    fn_end = html.find("\n}", fn_start)
    if fn_end < 0:
        raise SystemExit("ERRO: fim da função OpenRouter não encontrado.")
    fn_end += 2
    replacement = """const RVTEC_MODEL_FALLBACK=[
 {id:'nvidia/nemotron-3-ultra-550b-a55b:free',name:'NVIDIA Nemotron 3 Ultra — principal gratuito'},
 {id:'~google/gemini-hydrogen-latest',name:'Gemini Hydrogen — pago por uso'},
 {id:'nvidia/nemotron-3.5-super-vl:free',name:'NVIDIA Nemotron 3.5 Super VL — visão gratuita'}
];
async function rvtecOpenRouterHeaders(){
 if(!cloudUser||typeof cloudUser.getIdToken!=='function')throw new Error('Sessão Firebase não disponível. Entre novamente no aplicativo.');
 return {'Content-Type':'application/json','Authorization':'Bearer '+await cloudUser.getIdToken()};
}
async function rvtecLoadOpenRouterModels(){
 const select=$('aiModelSelect'),status=$('aiModelStatus');if(!select)return;
 try{
  const response=await fetch(RVTEC_OPENROUTER_URL+'/models',{method:'GET',headers:await rvtecOpenRouterHeaders()});
  let data={};try{data=await response.json();}catch(_){}
  if(!response.ok)throw new Error(data.error||('Worker respondeu HTTP '+response.status+'.'));
  const models=Array.isArray(data.data)?data.data.filter(m=>m&&m.id):[];
  if(!models.length)throw new Error('Servidor sem modelos disponíveis.');
  select.innerHTML='';
  models.forEach(m=>{const o=document.createElement('option');o.value=m.id;o.textContent=m.name||m.id;select.appendChild(o);});
  if(status)status.textContent=models.length+' modelos carregados do OpenRouter.';
 }catch(e){
  select.innerHTML='';
  RVTEC_MODEL_FALLBACK.forEach(m=>{const o=document.createElement('option');o.value=m.id;o.textContent=m.name;select.appendChild(o);});
  if(status)status.textContent='Catálogo indisponível; modelos configurados exibidos. '+(e.message||e);
 }
}
async function rvtecOpenRouterGenerate(question, context){
 const model=$('aiModelSelect')?.value||RVTEC_MODEL_FALLBACK[0].id;
 const response=await fetch(RVTEC_OPENROUTER_URL+'/chat',{
  method:'POST',headers:await rvtecOpenRouterHeaders(),
  body:JSON.stringify({question,context,mode:'single',model})
 });
 let data={};try{data=await response.json();}catch(_){}
 if(!response.ok)throw new Error(data.error||('Worker respondeu HTTP '+response.status+'.'));
 if(!data.answer)throw new Error('O Worker não retornou uma resposta válida.');
 return data.answer;
}
document.addEventListener('DOMContentLoaded',rvtecLoadOpenRouterModels);"""
    html = html[:start] + marker + "\n" + replacement + html[fn_end:]
    if html == original:
        raise SystemExit("ERRO: nenhuma alteração aplicada.")
    if "<title>RVTEC 1.8.7</title>" not in html:
        raise SystemExit("ERRO: título 1.8.7 não confirmado.")
    if "Sem seleção, o envio usa Gemini nativo." in html:
        raise SystemExit("ERRO: texto de fallback Gemini ainda existe.")
    if "async function rvtecAskAI(){\n const status" not in html:
        raise SystemExit("ERRO: bloqueio do fallback Gemini não confirmado.")
    if 'id="aiModelSelect"' not in html or "rvtecLoadOpenRouterModels" not in html:
        raise SystemExit("ERRO: seletor/carregamento dos modelos OpenRouter não confirmado.")
    if "model:'openrouter/auto'" in html:
        raise SystemExit("ERRO: chamada fixa openrouter/auto ainda existe.")

    path.write_text(html, encoding="utf-8")
    print(f"OK: corrigido {path} ({len(original)} -> {len(html)} caracteres)")

def main():
    if len(sys.argv) > 1:
        targets = [Path(sys.argv[1])]
    else:
        roots = [Path("app/src/main/assets"), Path("app/src/main/res/raw")]
        targets = [p / "index.html" for p in roots if (p / "index.html").is_file()]
        if not targets:
            targets = list(Path("app/src/main").rglob("index.html"))
    if len(targets) != 1:
        raise SystemExit(f"ERRO: esperado exatamente um index.html de produção; encontrados: {targets}")
    patch(targets[0])

if __name__ == "__main__":
    main()
