from pathlib import Path

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")

replacements = [
(
'''<div><label>Máquina *</label><select id="orderMachine"></select></div>
<div style="margin-top:12px"><label>Defeito *</label>''',
'''<div><label>Máquina *</label><select id="orderMachine"></select></div>
<div style="margin-top:12px"><label>Especialidade *</label><select id="orderSpecialty"><option value="">Selecione a especialidade</option><option value="Elétrica">Elétrica</option><option value="Mecânica">Mecânica</option><option value="Hidráulica">Hidráulica</option><option value="Melhoria">Melhoria</option></select></div>
<div style="margin-top:12px"><label>Defeito ou melhoria *</label>'''
),
(
'''const machine=Number($('orderMachine')?.value),desc=$('orderDesc')?.value.trim()||'';
 if(!machine||!desc)return alert('Selecione a máquina e descreva o defeito.');''',
'''const machine=Number($('orderMachine')?.value),specialty=$('orderSpecialty')?.value||'',desc=$('orderDesc')?.value.trim()||'';
 if(!machine||!specialty||!desc)return alert('Selecione a máquina, a especialidade e descreva o defeito ou melhoria.');'''
),
(
'''const o={id:Date.now(),machine,priority:'Normal',requester:userProfile?.name||cloudUser?.email||'Técnico',area:m?.sector||'Não definida',desc,status:'Aberta',''',
'''const o={id:Date.now(),machine,specialty,priority:'Normal',requester:userProfile?.name||cloudUser?.email||'Técnico',area:m?.sector||'Não definida',desc,status:'Aberta','''
),
(
'''db.orders.unshift(o);$('orderDesc').value='';save();rvtecRenderOrders();''',
'''db.orders.unshift(o);$('orderDesc').value='';$('orderSpecialty').value='';save();rvtecRenderOrders();'''
),
(
'''Prioridade: ${esc(o.priority)} • Área: ${esc(o.area||'Não definida')} • ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}''',
'''Especialidade: ${esc(o.specialty||'Não definida')} • Prioridade: ${esc(o.priority)} • Área: ${esc(o.area||'Não definida')} • ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}'''
),
(
'''<div class="rvtec-os-history"><strong>Histórico da OS</strong><br>${history||'Abertura registrada.'}${o.escalatedAt?'<br><strong>Escalonada:</strong> '+new Date(o.escalatedAt).toLocaleString('pt-BR'):''}</div>''',
'''<details class="rvtec-os-history" style="margin-top:10px"><summary><strong>Histórico da OS</strong> <span class="muted">(opcional)</span></summary><div style="margin-top:10px">${history||'Abertura registrada.'}${o.escalatedAt?'<br><strong>Escalonada:</strong> '+new Date(o.escalatedAt).toLocaleString('pt-BR'):''}</div></details>'''
),
(
'''<div class="rvtec-os-detail"><div><label>Causa da falha</label><textarea id="rvdiag${o.id}" rows="2">${esc(o.diagnosis||'')}</textarea></div><div style="grid-column:1/-1"><label>Solução aplicada</label><textarea id="rvwork${o.id}" rows="2">${esc(o.solution||o.workDone||'')}</textarea></div><details class="rvtec-os-parts" style="grid-column:1/-1"><summary>Peças utilizadas e estoque</summary><textarea id="rvparts${o.id}" rows="2" aria-label="Observações sobre peças utilizadas">${esc(o.partsNotes||'')}</textarea></details></div>''',
'''<div class="rvtec-os-detail"><div><label>Causa da falha</label><textarea id="rvdiag${o.id}" rows="2">${esc(o.diagnosis||'')}</textarea></div><div style="grid-column:1/-1"><label>Solução aplicada</label><textarea id="rvwork${o.id}" rows="2">${esc(o.solution||o.workDone||'')}</textarea></div><details class="rvtec-os-parts" style="grid-column:1/-1"><summary>Peças utilizadas <span class="muted">(opcional)</span></summary><textarea id="rvparts${o.id}" rows="2" aria-label="Observações sobre peças utilizadas">${esc(o.partsNotes||'')}</textarea></details><details style="grid-column:1/-1"><summary><strong>Testes e medições</strong> <span class="muted">(opcional)</span></summary><textarea id="rvtests${o.id}" rows="3" placeholder="Descreva testes, valores e resultados...">${esc(o.tests||'')}</textarea></details></div>'''
),
(
'''const diagnosis=$('rvdiag'+id)?.value||'',parts=$('rvparts'+id)?.value||'',work=$('rvwork'+id)?.value||'';
 o.diagnosis=diagnosis.trim();o.partsNotes=parts.trim();o.workDone=work.trim();o.solution=work.trim();''',
'''const diagnosis=$('rvdiag'+id)?.value||'',parts=$('rvparts'+id)?.value||'',tests=$('rvtests'+id)?.value||'',work=$('rvwork'+id)?.value||'';
 o.diagnosis=diagnosis.trim();o.partsNotes=parts.trim();o.tests=tests.trim();o.workDone=work.trim();o.solution=work.trim();'''
),
(
'''<div class="muted">${esc(o.desc||'Sem descrição')} • ${esc(o.status)}</div>''',
'''<div class="muted">${esc(o.desc||'Sem descrição')} • Especialidade: ${esc(o.specialty||'Não definida')} • ${esc(o.status)}</div>'''
),
(
'''<details style="margin-top:12px"><summary><strong>Testes e medições</strong> <span class="muted">(opcional)</span></summary>''',
'''<details style="margin-top:12px"><summary><strong>Testes e medições</strong> <span class="muted">(opcional)</span></summary>'''
)
]

for old, new in replacements:
    if old not in html:
        raise SystemExit("Trecho esperado não encontrado; patch cancelado: " + old[:100].replace("\n", " "))
    html = html.replace(old, new, 1)

# Exibe especialidade também nas ordens convertidas de paradas, quando a origem tiver essa informação.
html = html.replace("area:'Não definida',desc:'Atendimento da parada: '+stop.cause", "area:'Não definida',specialty:stop.specialty||'Não definida',desc:'Atendimento da parada: '+stop.cause", 1)

# Histórico opcional nos apontamentos, sem remover o histórico existente.
needle = '''<div class="muted">${esc(o.desc||'Sem descrição')} • Especialidade: ${esc(o.specialty||'Não definida')} • ${esc(o.status)}</div>'''
history = '''<details style="margin-top:12px"><summary><strong>Histórico da OS</strong> <span class="muted">(opcional)</span></summary><div style="margin-top:10px">${(o.history||[]).map(x=>new Date(x.at).toLocaleString('pt-BR')+' — '+esc(x.event)+(x.detail?' — '+esc(x.detail):'')).join('<br>')||'Abertura registrada.'}</div></details>'''
if needle not in html:
    raise SystemExit("Cabeçalho do apontamento não encontrado para incluir histórico.")
html = html.replace(needle, needle + history, 1)

checks = [
    'id="orderSpecialty"',
    'value="Elétrica"',
    'value="Mecânica"',
    'value="Hidráulica"',
    'value="Melhoria"',
    'o.tests=tests.trim()',
    'Histórico da OS</strong> <span class="muted">(opcional)</span>',
    'Testes e medições</strong> <span class="muted">(opcional)</span>'
]
for check in checks:
    if check not in html:
        raise SystemExit("Validação pós-patch falhou: " + check)

p.write_text(html, encoding="utf-8")
print("OK: especialidades na OS; peças, testes e histórico opcionais/recolhíveis; campos salvos.")
