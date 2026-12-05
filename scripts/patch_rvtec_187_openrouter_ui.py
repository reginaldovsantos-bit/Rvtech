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

    # The Android source already contains the native OpenRouter picker
    # (rvtec-openrouter-native-185). Keep that implementation and align the
    # Gemini Hydrogen ID with the Worker allow-list alias.
    worker = 'const WORKER = "https://rvtec-openrouter.reginaldovsantos.workers.dev";'
    if worker not in html:
        raise SystemExit("ERRO: bloco nativo OpenRouter/URL do Worker não encontrado no HTML Android.")
    old_hydrogen = "google/gemini-hydrogen-latest"
    new_hydrogen = "~google/gemini-hydrogen-latest"
    if old_hydrogen in html:
        html = html.replace(old_hydrogen, new_hydrogen)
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
    if 'id:"google/gemini-hydrogen-latest"' in html or 'id = "google/gemini-hydrogen-latest"' in html:
        raise SystemExit("ERRO: alias Gemini Hydrogen antigo ainda existe.")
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
 ].join('\n');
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
    if html == original:
        raise SystemExit("ERRO: nenhuma alteração aplicada.")
    if "<title>RVTEC 1.8.7</title>" not in html:
        raise SystemExit("ERRO: título 1.8.7 não confirmado.")
    if "Sem seleção, o envio usa Gemini nativo." in html:
        raise SystemExit("ERRO: texto de fallback Gemini ainda existe.")
    if "async function rvtecAskAI(){\n const status" not in html:
        raise SystemExit("ERRO: bloqueio do fallback Gemini não confirmado.")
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
