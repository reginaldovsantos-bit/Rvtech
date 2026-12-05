#!/usr/bin/env python3
"""Apply the RVTEC 1.8.7 OpenRouter-only conversation UI corrections. Fail closed on drift."""
from pathlib import Path
import re
import sys

def patch(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    original = html

    replacements = {
        "<title>RVTEC 1.8.5</title>": "<title>RVTEC 1.8.7</title>",
        "Selecione um modelo para usar OpenRouter. Sem seleção, o envio usa Gemini nativo.":
            "A conversa técnica usa exclusivamente OpenRouter. Selecione um dos modelos disponíveis.",
        "// Assistente IA RVTEC: chamada direta via Firebase AI Logic + Gemini Developer API.":
            "// Conversa técnica RVTEC exclusivamente via OpenRouter.",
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

    # Remove legacy native AI implementation and its Firebase AI Logic bridge.
    legacy_start = html.find("// Firebase AI Logic é chamado pelo SDK Android nativo")
    if legacy_start >= 0:
        legacy_end = html.find("</script>", legacy_start)
        if legacy_end < 0: raise SystemExit("ERRO: bloco legado de IA nativa sem fechamento.")
        html = html[:legacy_start] + "/* Integração antiga removida: OpenRouter é o único provedor. */\n" + html[legacy_end + len("</script>"): ]
    html = html.replace("// Assistente IA RVTEC: chamada direta via Firebase AI Logic + Gemini Developer API.", "// Assistente IA RVTEC: provedor exclusivo OpenRouter.")
    html = html.replace("const RVTEC_AI_MODEL = 'gemini-2.5-flash';", "const RVTEC_AI_PROVIDER = 'openrouter';")
    # Disable photo identification until a tested OpenRouter vision implementation is available.
    photo_start = "async function rvtecAnalyzePart(){"
    photo_end = "function rvtecSaveIdentifiedPart(){"
    pa, pb = html.find(photo_start), html.find(photo_end, html.find(photo_start))
    if pa >= 0 and pb > pa:
        replacement = "async function rvtecAnalyzePart(){const s=$('partPhotoStatus');if(s)s.textContent='Identificação por imagem temporariamente desativada; não há fallback de IA.';}\n"
        html = html[:pa] + replacement + html[pb:]
    # Remove the old wrapper that called the retired native AI bridge.
    wrapper_start = html.find("// A IA consulta os apontamentos concluídos junto ao histórico já existente.")
    if wrapper_start >= 0:
        wrapper_end = html.find("</script>", wrapper_start)
        if wrapper_end < 0: raise SystemExit("ERRO: wrapper legado sem fechamento.")
        html = html[:wrapper_start] + "// O contexto operacional é enviado pelo cliente OpenRouter.\n" + html[wrapper_end:]
    html = html.replace('const ids=["nvidia/nemotron-3-ultra-550b-a55b:free","google/gemini-hydrogen-latest","nvidia/nemotron-3.5-super-vl:free"];', 'const ids=["nvidia/nemotron-3-ultra-550b-a55b:free","nvidia/nemotron-3.5-super-vl:free"];')
    html = html.replace('if(state.models.length!==3) throw new Error("O Worker não retornou os três modelos configurados.");', 'if(state.models.length!==2) throw new Error("O Worker não retornou os dois modelos configurados.");')
    html = html.replace('status.textContent="3 modelos OpenRouter carregados. Modelo principal selecionado automaticamente.";', 'status.textContent="2 modelos OpenRouter carregados. Modelo principal selecionado automaticamente.";')

    # The OpenRouter handler exclusively owns the technical chat send action.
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

    # The Android source contains the native OpenRouter picker. Gemini is not an allowed provider or fallback.
    worker = 'const WORKER = "https://rvtec-openrouter.reginaldovsantos.workers.dev";'
    if worker not in html:
        raise SystemExit("ERRO: bloco nativo OpenRouter/URL do Worker não encontrado no HTML Android.")
    model_ui_patch = r"""
  const state = { models: [], loading: false };
  function syncVisibleModelSelect() {
    const select=$("aiModelSelect"), status=$("aiModelStatus");
    if(!select) return;
    select.replaceChildren();
    if(!state.models.length) {
      const option=document.createElement("option"); option.value=""; option.textContent="Nenhum modelo disponível"; select.append(option);
      if(status) status.textContent="Não foi possível carregar os modelos OpenRouter.";
      return;
    }
    state.models.forEach((model,i)=>{
      const option=document.createElement("option"); option.value=model.id;
      option.textContent=model.name||model.id; select.append(option);
      if(i===0) select.value=model.id;
    });
    if(status) status.textContent=state.models.length+" modelos OpenRouter disponíveis. Modelo principal selecionado.";
  }
"""
    state_anchor = '  const state = { models: [], loading: false };'
    if state_anchor not in html:
        raise SystemExit("ERRO: estado de modelos OpenRouter não encontrado.")
    html = html.replace(state_anchor, model_ui_patch.strip(), 1)
    model_anchor = '      state.models=ids.map(id=>available.find(m=>m.id===id)).filter(Boolean);'
    if model_anchor not in html:
        raise SystemExit("ERRO: atribuição de modelos OpenRouter não encontrada.")
    html = html.replace(model_anchor, model_anchor + '\n      syncVisibleModelSelect();', 1)
    error_anchor = '    } catch(e) { status.textContent="Falha OpenRouter: "+e.message; }'
    if error_anchor not in html:
        raise SystemExit("ERRO: tratamento de erro OpenRouter não encontrado.")
    html = html.replace(error_anchor, '    } catch(e) { status.textContent="Falha OpenRouter: "+e.message; const visible=$("aiModelStatus"); if(visible)visible.textContent="Falha ao conectar: "+e.message; }', 1)
    selected_anchor = '    const selected=[...$("rvtec-openrouter-models").querySelectorAll("input:checked")].map(x=>x.value).slice(0,3);'
    if selected_anchor not in html:
        raise SystemExit("ERRO: seleção de modelos OpenRouter não encontrada.")
    html = html.replace(selected_anchor, '    const checked=[...$("rvtec-openrouter-models").querySelectorAll("input:checked")].map(x=>x.value).slice(0,3);\n    const visibleModel=$("aiModelSelect")?.value;\n    const selected=checked.length?checked:(visibleModel?[visibleModel]:[]);', 1)

    required = [
        'panel.id = "rvtec-openrouter-native-picker"',
        'request("/models")',
        'request("/chat"',
        'id="rvtec-openrouter-models"',
        'document.addEventListener("DOMContentLoaded",install',
        'new MutationObserver(install)'
    ]
    for item in required:
        if item not in html:
            raise SystemExit(f"ERRO: integração OpenRouter Android incompleta: {item}")
    if "model:'openrouter/auto'" in html or 'model:"openrouter/auto"' in html:
        raise SystemExit("ERRO: modelo automático genérico ainda existe.")
    # Keep the stopped-machine dashboard alert visible for 10 seconds per machine.
    old_rotation = "setInterval(rvtecRotateDashboardOrderAlert,2500)"
    new_rotation = "setInterval(rvtecRotateDashboardOrderAlert,20000)"
    if old_rotation in html:
        html = html.replace(old_rotation, new_rotation, 1)
    elif new_rotation not in html:
        raise SystemExit("ERRO: temporizador de alternância das máquinas paradas não encontrado.")

    # Replace the legacy large machine cards with the compact colored number grid.
    if '<div id="machineList"></div>' not in html:
        raise SystemExit("ERRO: lista antiga de cartões de máquinas não encontrada.")
    html = html.replace('<div id="machineList"></div>', '<div id="machineList" class="hidden" aria-hidden="true"></div>', 1)
    compact_css = '''
/* RVTEC compact machine selector: colored tiles, number only */
#rvtecMachineGrid,.rvtec-machine-grid{grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:7px!important}
#machineList{display:none!important}
#rvtecMachineGrid .rvtec-machine-tile small,.rvtec-machine-grid .rvtec-machine-tile small{display:none!important}
#rvtecMachineGrid .rvtec-machine-tile,.rvtec-machine-grid .rvtec-machine-tile{min-height:58px!important;padding:6px 2px!important;border-radius:10px!important}
#rvtecMachineGrid .rvtec-machine-tile strong,.rvtec-machine-grid .rvtec-machine-tile strong{font-size:clamp(15px,4vw,21px)!important}
'''
    if '/* RVTEC compact machine selector: colored tiles, number only */' not in html:
        html = html.replace('</style>', compact_css + '\\n</style>', 1)
    old_small = "<small>${st.key==='green'?'OPERAÇÃO':st.label}</small>"
    if old_small in html:
        html = html.replace(old_small, '', 1)
    # Add actual production capture and production-loss indicators, using existing machine and stop records.
    if '<h2>Gráficos de manutenção</h2>' not in html:
        raise SystemExit("ERRO: tela de gráficos não encontrada.")
    html = html.replace('<h2>Gráficos de manutenção</h2>', '<h2>Indicadores</h2>', 1)
    production_panel = """
<div class="panel" id="rvtecProductionIndicators">
 <h3>Produção realizada e produção perdida</h3>
 <p class="muted">Registre os quilos efetivamente produzidos. A perda é estimada pela capacidade cadastrada (kg/h) durante as paradas registradas.</p>
 <div class="formgrid">
  <div><label for="rvtecProdMachine">Máquina</label><select id="rvtecProdMachine"></select></div>
  <div><label for="rvtecProdDate">Data</label><input id="rvtecProdDate" type="date"></div>
  <div><label for="rvtecProdShift">Turno</label><select id="rvtecProdShift"><option>1º turno</option><option>2º turno</option><option>3º turno</option><option>Administrativo</option></select></div>
  <div><label for="rvtecProdKg">Produção realizada (kg)</label><input id="rvtecProdKg" type="number" min="0" step="0.1" placeholder="Quilos produzidos"></div>
 </div>
 <div class="actions"><button class="primary" type="button" onclick="rvtecSaveProductionRecord()">Registrar produção</button></div>
 <div class="grid">
  <div class="stat"><span>Produção realizada</span><strong id="rvtecProducedTotal">0 kg</strong></div>
  <div class="stat"><span>Produção perdida estimada</span><strong id="rvtecLostTotal">0 kg</strong></div>
 </div>
 <div id="rvtecProductionByMachine" class="muted">Sem registros de produção.</div>
</div>
"""
    if 'id="rvtecProductionIndicators"' not in html:
        chart_anchor = '<div class="panel">\n <div class="formgrid">\n  <div><label for="chartType">'
        if chart_anchor not in html:
            raise SystemExit("ERRO: painel de filtros de gráficos não encontrado.")
        html = html.replace(chart_anchor, production_panel + chart_anchor, 1)
    production_js = """
<script id="rvtec-production-indicators">
function rvtecProductionStore(){db.productionRecords=Array.isArray(db.productionRecords)?db.productionRecords:[];return db.productionRecords;}
function rvtecRenderProductionIndicators(){
 const machine=$('rvtecProdMachine');if(!machine)return;
 const current=machine.value;
 machine.innerHTML=(db.machines||[]).map(m=>'<option value="'+String(m.id)+'">'+esc(m.name)+'</option>').join('')||'<option value="">Cadastre uma máquina</option>';
 if(current&&[...machine.options].some(o=>o.value===current))machine.value=current;
 if(!$('rvtecProdDate').value)$('rvtecProdDate').value=new Date().toISOString().slice(0,10);
 const records=rvtecProductionStore(),total=records.reduce((s,r)=>s+Math.max(0,Number(r.kg)||0),0);
 const losses=(db.stops||[]).reduce((sum,s)=>{
  const m=(db.machines||[]).find(x=>String(x.id)===String(s.machine)),rate=Number(m&&m.kgH)||0;
  if(!rate||!s.start)return sum;
  const a=new Date(s.start).getTime(),b=s.end?new Date(s.end).getTime():Date.now();
  return sum+rate*Math.max(0,b-a)/3600000;
 },0);
 $('rvtecProducedTotal').textContent=total.toLocaleString('pt-BR',{maximumFractionDigits:1})+' kg';
 $('rvtecLostTotal').textContent=losses.toLocaleString('pt-BR',{maximumFractionDigits:1})+' kg';
 const ids=[...new Set([...records.map(r=>String(r.machine)),...(db.machines||[]).map(m=>String(m.id))])];
 $('rvtecProductionByMachine').innerHTML=ids.length?'<table><tr><th>Máquina</th><th>Produzido</th><th>Perdido estimado</th></tr>'+ids.map(id=>{
  const m=(db.machines||[]).find(x=>String(x.id)===id),produced=records.filter(r=>String(r.machine)===id).reduce((s,r)=>s+Math.max(0,Number(r.kg)||0),0);
  const lost=(db.stops||[]).filter(s=>String(s.machine)===id&&s.start).reduce((s,x)=>s+(Number(m&&m.kgH)||0)*Math.max(0,((x.end?new Date(x.end):new Date())-new Date(x.start))/3600000),0);
  return '<tr><td>'+esc(m&&m.name||'Máquina removida')+'</td><td>'+produced.toLocaleString('pt-BR',{maximumFractionDigits:1})+' kg</td><td>'+lost.toLocaleString('pt-BR',{maximumFractionDigits:1})+' kg</td></tr>';
 }).join('')+'</table>':'Sem máquinas cadastradas.';
}
function rvtecSaveProductionRecord(){
 const machine=$('rvtecProdMachine').value,date=$('rvtecProdDate').value,kg=Number($('rvtecProdKg').value),shift=$('rvtecProdShift').value;
 if(!machine)return alert('Selecione uma máquina.');
 if(!date)return alert('Informe a data da produção.');
 if(!Number.isFinite(kg)||kg<0)return alert('Informe uma quantidade válida em kg.');
 const records=rvtecProductionStore();records.push({id:'prod-'+Date.now(),machine:machine,date:date,shift:shift,kg:kg,createdAt:new Date().toISOString(),createdBy:(userProfile&&userProfile.name)||(cloudUser&&cloudUser.email)||''});
 save();$('rvtecProdKg').value='';rvtecRenderProductionIndicators();alert('Produção registrada.');
}
</script>
"""
    if 'id="rvtec-production-indicators"' not in html:
        insert_at = html.rfind('</body>')
        if insert_at < 0:
            raise SystemExit("ERRO: fechamento body não encontrado.")
        html = html[:insert_at] + production_js + '\n' + html[insert_at:]
    if "if(id==='graficos')renderCharts();" in html:
        html = html.replace("if(id==='graficos')renderCharts();", "if(id==='graficos'){renderCharts();rvtecRenderProductionIndicators();}", 1)
    if 'rvtecProductionStore' not in html:
        raise SystemExit("ERRO: funções de produção não foram inseridas.")

    # Expose the authenticated OpenRouter sender for the OS diagnosis action.
    openrouter_anchor = "  function install() {"
    openrouter_expose = """  window.rvtecOpenRouterAskWithPrompt = async function(prompt) {
    const field=$("aiQuestion");
    if(!field) throw new Error("Campo da IA não encontrado.");
    field.value=String(prompt||"");
    if(!state.models.length) await loadModels();
    const selected=$("rvtec-openrouter-models");
    if(!selected || !selected.querySelector("input:checked")) throw new Error("Nenhum modelo OpenRouter disponível.");
    await ask();
  };
"""
    if openrouter_anchor not in html:
        raise SystemExit("ERRO: ponto de integração com o envio OpenRouter não encontrado.")
    html = html.replace(openrouter_anchor, openrouter_expose + openrouter_anchor, 1)

    # Offer a compact, technician-triggered AI diagnosis only after OS acceptance.
    os_anchor = '<div class="rvtec-os-actions">${open?`<button class="primary" onclick="tab(\'apontamentos\');setTimeout(()=>document.getElementById(\'rvtec-ap-${o.id}\')?.scrollIntoView({behavior:\'smooth\',block:\'start\'}),80)">Abrir apontamento técnico</button>`:\'\'}</div>'
    os_replacement = '<div class="rvtec-os-actions">${open?`<button class="primary" onclick="tab(\'apontamentos\');setTimeout(()=>document.getElementById(\'rvtec-ap-${o.id}\')?.scrollIntoView({behavior:\'smooth\',block:\'start\'}),80)">Abrir apontamento técnico</button>`:\'\'}${open&&ack&&o.status===\'Em atendimento\'?\'<button type="button" class="rvtec-os-ai-diagnosis" onclick="rvtecRequestOrderDiagnosis(\'+o.id+\')">Diagnóstico IA</button>\':\'\'}</div>'
    if os_anchor not in html:
        raise SystemExit("ERRO: área de ações da OS não encontrada para o botão de diagnóstico.")
    html = html.replace(os_anchor, os_replacement, 1)
    diagnosis_js = """
<style id="rvtec-os-ai-diagnosis-style">
.rvtec-os-ai-diagnosis{display:inline-flex!important;align-items:center;justify-content:center;width:auto!important;min-height:30px!important;padding:5px 9px!important;margin:4px 0!important;font-size:11px!important;font-weight:600!important;line-height:1.1!important;border:1px solid var(--primary,#1877b9)!important;border-radius:8px!important;background:transparent!important;color:var(--primary,#1877b9)!important}
</style>
<script id="rvtec-os-ai-diagnosis">
const rvtecOriginalAcknowledgeOrder=window.rvtecAcknowledgeOrder;
if(typeof rvtecOriginalAcknowledgeOrder==='function'){
 window.rvtecAcknowledgeOrder=function(id){
  rvtecOriginalAcknowledgeOrder(id);
  if(typeof rvtecRenderOrders==='function')rvtecRenderOrders();
 };
}
async function rvtecRequestOrderDiagnosis(id){
 const o=(db.orders||[]).find(x=>String(x.id)===String(id));
 if(!o||o.status!=='Em atendimento'||!o.acknowledgedAt)return alert('O diagnóstico IA fica disponível após aceitar a OS.');
 const currentName=(userProfile&&userProfile.name)||(cloudUser&&cloudUser.email)||'';
 if(o.assignee&&currentName&&String(o.assignee).toLowerCase()!==String(currentName).toLowerCase())return alert('Somente o técnico responsável por esta OS pode solicitar o diagnóstico.');
 const machine=(db.machines||[]).find(m=>String(m.id)===String(o.machine));
 const relatedStops=(db.stops||[]).filter(s=>String(s.machine)===String(o.machine)).slice(0,10);
 const relatedOrders=(db.orders||[]).filter(x=>String(x.machine)===String(o.machine)&&String(x.id)!==String(o.id)).slice(0,10);
 const history=(o.history||[]).slice(-12).map(x=>(x.event||'')+(x.detail?': '+x.detail:'')).join(' | ');
 const prompt=[
 'Faça um diagnóstico técnico orientativo desta ordem de serviço. Não invente medições nem declare causa confirmada sem evidência. Separe hipóteses, verificações seguras, medições necessárias e critérios para confirmar a causa. Respeite procedimentos de segurança e bloqueio/etiquetagem.',
 'OS: #'+String(o.id).slice(-5),
 'Máquina: '+(machine&&machine.name||o.machine),
 'Setor: '+(machine&&machine.sector||o.area||'Não informado'),
 'Capacidade: '+(machine&&machine.kgH?machine.kgH+' kg/h':'Não informada'),
 'Especialidade: '+(o.specialtyAtAcceptance||o.area||'Não informada'),
 'Defeito relatado: '+(o.desc||'Não informado'),
 'Diagnóstico já registrado: '+(o.diagnosis||'Nenhum'),
 'Histórico desta OS: '+(history||'Sem eventos adicionais'),
 'Paradas recentes da máquina: '+JSON.stringify(relatedStops.map(s=>({cause:s.cause,start:s.start,end:s.end,solution:s.solution,notes:s.notes}))),
 'OS anteriores da máquina: '+JSON.stringify(relatedOrders.map(x=>({desc:x.desc,diagnosis:x.diagnosis,solution:x.solution,status:x.status})))
 ].join('\\n');
 const field=document.getElementById('aiQuestion');
 if(!field)return alert('Campo da IA RVTEC não encontrado.');
 if(typeof tab==='function')tab('iaRvtec');
 field.value=prompt;
 field.focus();
 const send=document.getElementById('aiSendButton');
 if(!send)return alert('Botão de envio da IA não encontrado. A pergunta foi preenchida para envio manual.');
 if(typeof window.rvtecOpenRouterAskWithPrompt==='function'){
   await window.rvtecOpenRouterAskWithPrompt(prompt);
 }else{
   const status=document.getElementById('aiStatus');
   if(status)status.textContent='Pergunta da OS preparada. Selecione um modelo OpenRouter e toque em Enviar pergunta.';
 }
}
</script>
"""
    if 'id="rvtec-os-ai-diagnosis"' not in html:
        insert_at = html.rfind('</body>')
        if insert_at < 0:
            raise SystemExit("ERRO: fechamento body não encontrado para diagnóstico IA.")
        html = html[:insert_at] + diagnosis_js + '\n' + html[insert_at:]
    if 'rvtecRequestOrderDiagnosis' not in html or 'rvtec-os-ai-diagnosis' not in html:
        raise SystemExit("ERRO: botão/ação de diagnóstico IA não inseridos.")
    # Machine-specific technical dossier and QR access (no extra QR password).
    dossier_anchor = '<h3>Horas de parada — últimos 6 meses</h3>'
    dossier_html = '''
<div class="panel rvtec-machine-dossier" id="rvtecMachineDossier">
 <h3>Ficha técnica por QR Code</h3>
 <p class="muted">Consulta técnica desta máquina: falhas, diagramas, esquemas, inversores, gravimétrico, células de carga e calibração.</p>
 <div class="actions"><button type="button" class="secondary" onclick="rvtecPrintMachineQr()">Imprimir QR Code</button><button type="button" class="secondary" onclick="rvtecOpenMachineDossierEditor()">Editar ficha técnica</button></div>
 <div id="rvtecMachineQrPreview" class="panel" style="display:flex;gap:12px;align-items:center;flex-wrap:wrap"></div>
 <div id="rvtecMachineDossierEditor" class="hidden">
  <div class="formgrid">
   <div><label>Link dos diagramas elétricos / comando / potência</label><input id="rvtecDocElectrical" type="url" placeholder="Link do PDF"></div>
   <div><label>Link dos esquemas hidráulicos / pneumáticos</label><input id="rvtecDocFluid" type="url" placeholder="Link do PDF"></div>
   <div><label>Inversores — marca, modelo e parâmetros</label><textarea id="rvtecDocDrives" rows="4" placeholder="Identificação, parâmetros, backup e falhas"></textarea></div>
   <div><label>Gravimétrico — configuração e alarmes</label><textarea id="rvtecDocGravimetric" rows="4"></textarea></div>
   <div><label>Células de carga — identificação e calibração</label><textarea id="rvtecDocLoadCells" rows="4"></textarea></div>
   <div><label>Como calibrar a balança</label><textarea id="rvtecDocScale" rows="5" placeholder="Procedimento conforme manual do fabricante, pesos-padrão, zero, span e teste"></textarea></div>
   <div style="grid-column:1/-1"><label>Principais erros e soluções confirmadas</label><textarea id="rvtecDocFaults" rows="5" placeholder="Código / sintoma / causa confirmada / testes / solução / OS"></textarea></div>
  </div>
  <div class="actions"><button type="button" class="primary" onclick="rvtecSaveMachineDossier()">Salvar ficha técnica</button><button type="button" class="secondary" onclick="rvtecCloseMachineDossierEditor()">Cancelar</button></div>
 </div>
 <div id="rvtecMachineDossierSummary"></div>
</div>
'''
    if dossier_anchor not in html:
        raise SystemExit("ERRO: ponto de inserção da ficha técnica da máquina não encontrado.")
    if 'id="rvtecMachineDossier"' not in html:
        html = html.replace(dossier_anchor, dossier_html + '\\n' + dossier_anchor, 1)
    dossier_js = '''
<script id="rvtec-machine-dossier">
function rvtecMachineDossierUrl(machine){return location.origin+location.pathname+'?rvtecMachine='+encodeURIComponent(String(machine.id));}
function rvtecMachineDossierEscape(value){return esc(String(value||''));}
function rvtecRenderMachineDossier(){
 const m=(db.machines||[]).find(x=>String(x.id)===String(rvtecSelectedMachineId));if(!m)return;
 const d=m.technicalDossier||{};const qr=document.getElementById('rvtecMachineQrPreview');if(!qr)return;if(qr.dataset.machineId===String(m.id))return;qr.dataset.machineId=String(m.id);
 const url=rvtecMachineDossierUrl(m);const payload='RVTEC|MACHINE|'+String(m.id)+'|'+String(m.name||'');
 const qrUrl='https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=8&data='+encodeURIComponent(url);
 qr.innerHTML='<img alt="QR Code da máquina" width="132" height="132" src="'+qrUrl+'"><div><b>QR Code — '+rvtecMachineDossierEscape(m.name)+'</b><div class="muted">Escaneie para abrir a ficha desta máquina no RVTEC. Sem senha adicional do QR Code.</div><small class="muted">Identificador: '+rvtecMachineDossierEscape(payload)+'</small></div>';
 const summary=document.getElementById('rvtecMachineDossierSummary');if(summary){
  const rows=[['Diagramas elétricos / comando / potência',d.electrical],['Esquemas hidráulicos / pneumáticos',d.fluid],['Inversores e parâmetros',d.drives],['Gravimétrico',d.gravimetric],['Células de carga',d.loadCells],['Calibração da balança',d.scale],['Erros e soluções',d.faults]];
  summary.innerHTML=rows.map(r=>'<div class="item"><div><b>'+r[0]+'</b><div class="muted">'+(r[1]?rvtecMachineDossierEscape(r[1]).replace(/\\n/g,'<br>'):'Não cadastrado')+'</div></div></div>').join('')+'<small class="muted">Última atualização: '+(d.updatedAt?new Date(d.updatedAt).toLocaleString('pt-BR'):'Ainda não atualizada')+' • '+rvtecMachineDossierEscape(d.updatedBy||'')+'</small>';
 }
}
function rvtecOpenMachineDossierEditor(){
 const m=(db.machines||[]).find(x=>String(x.id)===String(rvtecSelectedMachineId));if(!m)return;const d=m.technicalDossier||{};
 const map={rvtecDocElectrical:'electrical',rvtecDocFluid:'fluid',rvtecDocDrives:'drives',rvtecDocGravimetric:'gravimetric',rvtecDocLoadCells:'loadCells',rvtecDocScale:'scale',rvtecDocFaults:'faults'};
 Object.keys(map).forEach(id=>{const el=document.getElementById(id);if(el)el.value=d[map[id]]||'';});document.getElementById('rvtecMachineDossierEditor').classList.remove('hidden');
}
function rvtecCloseMachineDossierEditor(){document.getElementById('rvtecMachineDossierEditor')?.classList.add('hidden');}
function rvtecSaveMachineDossier(){
 const m=(db.machines||[]).find(x=>String(x.id)===String(rvtecSelectedMachineId));if(!m)return;
 if(userProfile&&!['admin','supervisor'].includes(userProfile.role))return alert('Somente supervisor ou administrador pode atualizar a ficha técnica.');
 const map={rvtecDocElectrical:'electrical',rvtecDocFluid:'fluid',rvtecDocDrives:'drives',rvtecDocGravimetric:'gravimetric',rvtecDocLoadCells:'loadCells',rvtecDocScale:'scale',rvtecDocFaults:'faults'};const d=m.technicalDossier||{};
 Object.keys(map).forEach(id=>{const el=document.getElementById(id);d[map[id]]=el?el.value.trim():'';});
 d.updatedAt=new Date().toISOString();d.updatedBy=(userProfile&&userProfile.name)||(cloudUser&&cloudUser.email)||'Usuário';
 d.revisions=Array.isArray(d.revisions)?d.revisions:[];d.revisions.unshift({at:d.updatedAt,by:d.updatedBy,summary:'Atualização da ficha técnica'});d.revisions=d.revisions.slice(0,50);m.technicalDossier=d;save();const qr=document.getElementById('rvtecMachineQrPreview');if(qr)delete qr.dataset.machineId;rvtecRenderMachineDossier();rvtecCloseMachineDossierEditor();
}
function rvtecPrintMachineQr(){const m=(db.machines||[]).find(x=>String(x.id)===String(rvtecSelectedMachineId));if(!m)return;const url=rvtecMachineDossierUrl(m);const img='https://api.qrserver.com/v1/create-qr-code/?size=300x300&margin=10&data='+encodeURIComponent(url);const w=window.open('','_blank');if(!w)return alert('Permita a abertura de janela para imprimir o QR Code.');w.document.write('<html><head><title>QR '+rvtecMachineDossierEscape(m.name)+'</title></head><body style="font-family:Arial;text-align:center;padding:24px"><h2>'+rvtecMachineDossierEscape(m.name)+'</h2><img src="'+img+'" width="300"><p>Ficha técnica RVTEC</p><p>Identificador: '+rvtecMachineDossierEscape(m.id)+'</p><script>window.onload=function(){window.print()}<\\/script></body></html>');w.document.close();}
document.addEventListener('DOMContentLoaded',function(){
 const id=new URLSearchParams(location.search).get('rvtecMachine');if(!id)return;
 const tryOpen=()=>{if((db.machines||[]).some(m=>String(m.id)===String(id))){rvtecSelectedMachineId=id;render();return true;}return false;};
 if(!tryOpen()){let n=0;const timer=setInterval(()=>{n++;if(tryOpen()||n>30)clearInterval(timer);},500);}
 const detail=document.getElementById('rvtecMachineDetail');if(detail)new MutationObserver(()=>{if(!detail.classList.contains('hidden')&&typeof rvtecRenderMachineDossier==='function')rvtecRenderMachineDossier();}).observe(detail,{childList:true,subtree:true});
});
</script>
'''
    if 'id="rvtec-machine-dossier"' not in html:
        pos = html.rfind('</body>')
        if pos < 0: raise SystemExit("ERRO: fechamento body não encontrado para ficha técnica.")
        html = html[:pos] + dossier_js + '\\n' + html[pos:]
    # Refresh QR/document panel whenever a machine detail is rendered.
    detail_marker = "   <small class=\"muted\">MTBF e disponibilidade não são estimados sem horas reais de operação.</small></div>"

    if html == original:
        raise SystemExit("ERRO: nenhuma alteração aplicada.")
    if "<title>RVTEC 1.8.7</title>" not in html:
        raise SystemExit("ERRO: título 1.8.7 não confirmado.")
    if "Sem seleção, o envio usa Gemini nativo." in html:
        raise SystemExit("ERRO: texto de fallback Gemini ainda existe.")
    if "async function rvtecAskAI(){\n const status" not in html:
        raise SystemExit("ERRO: bloqueio do fallback Gemini não confirmado.")
    if re.search(r"gemini|Firebase AI Logic|rvtecGemini", html, re.I):
        raise SystemExit("ERRO: integração antiga ainda aparece no HTML final.")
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
