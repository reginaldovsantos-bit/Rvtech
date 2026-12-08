from pathlib import Path

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")

# 1) Especialidade selecionável na abertura da OS.
form_old = '''<div><label>Máquina *</label><select id="orderMachine"></select></div>
<div style="margin-top:12px"><label>Defeito *</label><textarea id="orderDesc" rows="3" placeholder="Descreva o problema encontrado..."></textarea></div>'''
form_new = '''<div><label>Máquina *</label><select id="orderMachine"></select></div>
<div style="margin-top:12px"><label>Especialidade *</label><select id="orderSpecialty"><option value="">Selecione a especialidade</option><option value="Elétrica">Elétrica</option><option value="Mecânica">Mecânica</option><option value="Hidráulica">Hidráulica</option><option value="Melhoria">Melhoria</option></select></div>
<div style="margin-top:12px"><label>Defeito / melhoria solicitada *</label><textarea id="orderDesc" rows="3" placeholder="Descreva o problema ou a melhoria solicitada..."></textarea></div>'''
if 'id="orderSpecialty"' not in html:
    if form_old not in html:
        raise SystemExit("Formulário de abertura da OS não localizado; sem alterações.")
    html = html.replace(form_old, form_new, 1)

# 2) Gravar especialidade na OS criada pelo formulário principal.
old_create = """const machine=Number($('orderMachine')?.value),desc=$('orderDesc')?.value.trim()||'';
 if(!machine||!desc)return alert('Selecione a máquina e descreva o defeito.');"""
new_create = """const machine=Number($('orderMachine')?.value),desc=$('orderDesc')?.value.trim()||'',specialty=$('orderSpecialty')?.value||'';
 if(!machine||!specialty||!desc)return alert('Selecione máquina, especialidade e descreva o defeito ou melhoria.');"""
if old_create not in html:
    raise SystemExit("Função addOrder principal não localizada; sem alterações.")
html = html.replace(old_create, new_create, 1)
old_obj = """const o={id:Date.now(),machine,priority:'Normal',requester:userProfile?.name||cloudUser?.email||'Técnico',area:m?.sector||'Não definida',desc,status:'Aberta',created:now,shift:rvtecShiftAt(now),escalationMinutes:15,acknowledgedAt:null,assignee:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',stopId:activeStop?.id||null,history:[]};"""
new_obj = """const o={id:Date.now(),machine,specialty,priority:'Normal',requester:userProfile?.name||cloudUser?.email||'Técnico',area:m?.sector||'Não definida',desc,status:'Aberta',created:now,shift:rvtecShiftAt(now),escalationMinutes:15,acknowledgedAt:null,assignee:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',stopId:activeStop?.id||null,history:[]};"""
if old_obj not in html:
    raise SystemExit("Objeto da OS não localizado; sem alterações.")
html = html.replace(old_obj, new_obj, 1)
html = html.replace("$('orderDesc').value='';save();rvtecRenderOrders();rvtecRenderApontamentos();", "$('orderDesc').value='';$('orderSpecialty').value='';save();rvtecRenderOrders();rvtecRenderApontamentos();", 1)

# 3) OS originada diretamente de parada recebe a especialidade escolhida no formulário, se houver.
old_stop = """const o={id:Date.now(),stopId:stop.id,machine:stop.machine,priority:'Alta',requester:stop.owner||'',area:'Não definida',desc:'Atendimento da parada: '+stop.cause,status:'Aberta',created,shift,escalationMinutes:15,acknowledgedAt:null,assignee:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',history:[]};"""
new_stop = """const o={id:Date.now(),stopId:stop.id,machine:stop.machine,specialty:stop.specialty||$('orderSpecialty')?.value||'Não definida',priority:'Alta',requester:stop.owner||'',area:'Não definida',desc:'Atendimento da parada: '+stop.cause,status:'Aberta',created,shift,escalationMinutes:15,acknowledgedAt:null,assignee:null,startedAt:null,finished:null,diagnosis:'',parts:'',workDone:'',history:[]};"""
if old_stop not in html:
    raise SystemExit("Criação de OS a partir de parada não localizada; sem alterações.")
html = html.replace(old_stop, new_stop, 1)

# 4) Exibir especialidade na lista de OS e recolher histórico por padrão.
old_summary = """Prioridade: ${esc(o.priority)} • Área: ${esc(o.area||'Não definida')} • ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}"""
new_summary = """Especialidade: ${esc(o.specialty||'Não definida')}<br>Prioridade: ${esc(o.priority)} • Área: ${esc(o.area||'Não definida')} • ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}"""
if old_summary not in html:
    raise SystemExit("Resumo da OS não localizado; sem alterações.")
html = html.replace(old_summary, new_summary, 1)
old_history = """<div class="rvtec-os-history"><strong>Histórico da OS</strong><br>${history||'Abertura registrada.'}${o.escalatedAt?'<br><strong>Escalonada:</strong> '+new Date(o.escalatedAt).toLocaleString('pt-BR'):''}</div>"""
new_history = """<details class="rvtec-os-history" style="margin-top:8px"><summary><strong>Histórico da OS</strong> <span class="muted">(opcional)</span></summary><div style="margin-top:8px">${history||'Abertura registrada.'}${o.escalatedAt?'<br><strong>Escalonada:</strong> '+new Date(o.escalatedAt).toLocaleString('pt-BR'):''}</div></details>"""
if old_history not in html:
    raise SystemExit("Histórico da OS não localizado; sem alterações.")
html = html.replace(old_history, new_history, 1)

# 5) Histórico também disponível na ficha de Apontamentos, recolhido por padrão.
old_ap = """<div class="muted">${esc(o.desc||'Sem descrição')} • ${esc(o.status)}</div>
   ${!started?"""
new_ap = """<div class="muted">${esc(o.desc||'Sem descrição')} • Especialidade: ${esc(o.specialty||'Não definida')} • ${esc(o.status)}</div>
   <details style="margin-top:10px"><summary><strong>Histórico da OS</strong> <span class="muted">(opcional)</span></summary><div class="muted" style="margin-top:8px">${(o.history||[]).map(x=>new Date(x.at).toLocaleString('pt-BR')+' — '+esc(x.event)+(x.detail?' — '+esc(x.detail):'')).join('<br>')||'Abertura registrada.'}</div></details>
   ${!started?"""
if old_ap not in html:
    raise SystemExit("Cabeçalho do cartão de Apontamentos não localizado; sem alterações.")
html = html.replace(old_ap, new_ap, 1)

# 6) Remover botão legado "Concluir" da renderização antiga da tela Ordens.
import re
html, removed = re.subn(
    r"\$\{o\.status!==['\"]Concluída['\"]\?\x60<div class=\"actions\"><button class=\"secondary\" onclick=\"finishOrder\(\$\{o\.id\}\)\">Concluir</button></div>\x60:['\"]['\"]\}",
    "",
    html,
    count=1
)
# O renderizador ativo já encaminha o técnico para Apontamentos; não deixar
# nenhum botão de encerramento na tela Ordens.
# Validar invariantes exigidos.
for token in ['id="orderSpecialty"', 'value="Elétrica"', 'value="Mecânica"', 'value="Hidráulica"', 'value="Melhoria"', 'specialty,priority:', 'ENCERRAR OS', 'Peças utilizadas', 'Testes e medições', 'Histórico da OS']:
    if token not in html:
        raise SystemExit("Validação falhou: "+token)
if 'onclick="finishOrder(' in html:
    raise SystemExit("Ainda existe botão legado de conclusão na tela Ordens.")

# 7) Na aba ORDENS, retirar somente o resumo de apontamento, o botão
# "Abrir apontamento técnico" e o histórico. A ficha de Apontamentos
# permanece intacta e continua responsável pelo início/encerramento.
render_start = html.find("function rvtecRenderOrders(){")
render_end = html.find("async function rvtecSubmitRequest(){", render_start)
if render_start < 0 or render_end < 0:
    raise SystemExit("Renderizador da aba ORDENS não localizado; sem alterações.")
orders_render = html[render_start:render_end]

pointing = '''  <div class="rvtec-pointing-summary" style="grid-column:1/-1;margin:8px 0;padding:9px 11px;border:1px solid var(--line);border-radius:10px;font-size:13px"><strong>Apontamento técnico</strong><br>${o.startedAt?'Técnico: '+esc(o.technician||o.assignee||'Não identificado')+' • Início: '+new Date(o.serviceStartAt||o.startedAt).toLocaleString('pt-BR'):'Aguardando início do apontamento'}${o.finished?'<br>Atendimento: '+(o.serviceMinutes??0)+' min • Máquina parada: '+(o.downtimeMinutes??0)+' min':o.startedAt?'<br>Máquina parada: '+(o.machineStopped?'Sim — '+(o.downtimeStartAt?new Date(o.downtimeStartAt).toLocaleString('pt-BR'):'início registrado'):'Não')+' • Atendimento em andamento':''}</div>
'''
if pointing not in orders_render:
    raise SystemExit("Quadro Apontamento técnico não corresponde ao esperado; sem alterações.")
orders_render = orders_render.replace(pointing, "", 1)

open_button = '''${open?`<button class="primary" onclick="tab('apontamentos');setTimeout(()=>document.getElementById('rvtec-ap-${o.id}')?.scrollIntoView({behavior:'smooth',block:'start'}),80)">Abrir apontamento técnico</button>`:''}'''
if open_button not in orders_render:
    raise SystemExit("Botão Abrir apontamento técnico não localizado; sem alterações.")
orders_render = orders_render.replace(open_button, "", 1)

history = '''  <details class="rvtec-os-history" style="margin-top:8px"><summary><strong>Histórico da OS</strong> <span class="muted">(opcional)</span></summary><div style="margin-top:8px">${history||'Abertura registrada.'}${o.escalatedAt?'<br><strong>Escalonada:</strong> '+new Date(o.escalatedAt).toLocaleString('pt-BR'):''}</div></details>
'''
if history not in orders_render:
    raise SystemExit("Bloco Histórico da OS não localizado; sem alterações.")
orders_render = orders_render.replace(history, "", 1)

for forbidden in ['class="rvtec-pointing-summary"', 'Abrir apontamento técnico', 'class="rvtec-os-history"']:
    if forbidden in orders_render:
        raise SystemExit("Elemento ainda presente na aba ORDENS: " + forbidden)
html = html[:render_start] + orders_render + html[render_end:]

p.write_text(html, encoding="utf-8")
print("OK: especialidades na OS; peças/testes/histórico opcionais; histórico recolhido; fechamento na aba Apontamentos.")
