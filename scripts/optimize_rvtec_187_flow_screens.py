from pathlib import Path
p=Path("app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")
old='<label>Observações</label><textarea id="stopNotes" placeholder="Informações adicionais..."></textarea><label>Ação corretiva</label><textarea id="stopSolution" placeholder="Descreva o serviço realizado para resolver a parada..."></textarea>'
new='<label>Observações <span class="muted">(opcional)</span></label><textarea id="stopNotes" rows="2" placeholder="Detalhes observados na abertura..."></textarea><input id="stopSolution" type="hidden" value=""><p class="muted rvtec-flow-hint">A causa e o horário são registrados agora. O serviço executado e a solução serão preenchidos no Apontamento, ao concluir o atendimento.</p>'
if old in h: h=h.replace(old,new,1)
elif 'rvtec-flow-hint' not in h: raise SystemExit("Campo de ação corretiva não localizado.")
old='<div class="muted">${esc(o.desc)}<br>Especialidade: ${esc(o.specialty||\'Não definida\')}<br>Prioridade: ${esc(o.priority)} • Área: ${esc(o.area||\'Não definida\')} • ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}<br>${open?\'Parada/aberta há: \'+elapsed:\'Duração: \'+elapsed} • ${esc(o.assignee||\'Aguardando aceite\')}</div>'
new='<div class="rvtec-os-quick"><span class="rvtec-os-status ${open?(ack?\'is-active\':\'is-open\'):\'is-done\'}">${open?(ack?\'EM ATENDIMENTO\':\'ABERTA\'):\'CONCLUÍDA\'}</span><span><b>Especialidade:</b> ${esc(o.specialty||\'Não definida\')}</span><span><b>Abertura:</b> ${o.created?new Date(o.created).toLocaleString(\'pt-BR\'):\'—\'}</span></div>'
if old in h: h=h.replace(old,new,1)
elif 'class="rvtec-os-quick"' not in h: raise SystemExit("Resumo da OS não localizado.")
old='<div class="rvtec-os-detail"><div><label>Causa da falha</label>'
new='<div class="rvtec-os-detail"><div class="rvtec-os-extra" style="grid-column:1/-1"><b>Defeito informado:</b> ${esc(o.desc)}<br><b>Prioridade:</b> ${esc(o.priority)} • <b>Área:</b> ${esc(o.area||\'Não definida\')} • <b>Turno:</b> ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}<br><b>${open?\'Tempo em aberto\':\'Duração\'}:</b> ${elapsed} • <b>Responsável:</b> ${esc(o.assignee||\'Aguardando aceite\')}</div><div><label>Causa da falha</label>'
if old in h: h=h.replace(old,new,1)
elif 'class="rvtec-os-extra"' not in h: raise SystemExit("Painel expansível da OS não localizado.")
style="""
<style id="rvtec-187-flow-screen-optimization">
#paradas>.panel:first-of-type,#ordens>.panel:has(#orderMachine){padding:13px}
#paradas .formgrid,#ordens .formgrid{gap:9px}
#paradas textarea,#ordens textarea{min-height:68px}
.rvtec-flow-hint{margin:8px 0 0;font-size:12px;line-height:1.4}
#orderList .item{padding:12px;gap:9px;align-items:flex-start}
#orderList .rvtec-os-head{align-items:center;gap:10px}
#orderList .rvtec-os-head h3{font-size:15px;line-height:1.3;margin:0 0 7px}
#orderList .rvtec-os-quick{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;font-size:12px;line-height:1.35;color:var(--muted)}
#orderList .rvtec-os-status{display:inline-flex;border-radius:7px;padding:5px 8px;font-size:10px;font-weight:900;background:#fff0d8;color:#925400}
#orderList .rvtec-os-status.is-active{background:#fff2bf;color:#684900}
#orderList .rvtec-os-status.is-done{background:#e5f5ed;color:#16845b}
#orderList .rvtec-os-toggle{flex:0 0 36px;width:36px;height:36px;padding:0;border-radius:9px;font-size:19px}
#orderList .rvtec-os-detail{padding-top:10px;border-top:1px solid var(--line)}
#orderList .rvtec-os-extra{font-size:12px;line-height:1.55;color:var(--muted);overflow-wrap:anywhere}
#rvtecApontamentosList .rvtec-ap-card{padding:13px;margin-bottom:10px}
#rvtecApontamentosList .rvtec-ap-card h3{font-size:15px;line-height:1.35;margin-bottom:6px}
#rvtecApontamentosList textarea{min-height:76px}
@media(max-width:520px){
#orderList .rvtec-os-quick{display:grid;grid-template-columns:1fr;gap:5px}
#orderList .rvtec-os-detail{grid-template-columns:minmax(0,1fr)}
#orderList .rvtec-os-detail>*{grid-column:1/-1!important}
#paradas .actions button,#ordens .actions button,#rvtecApontamentosList .rvtec-ap-actions button{min-height:42px}
}
</style>
"""
if 'id="rvtec-187-flow-screen-optimization"' not in h:
 pos=h.rfind('</body>')
 if pos<0: raise SystemExit('Fechamento final de body ausente')
 h=h[:pos]+style+'\n'+h[pos:]
for t in ['rvtec-187-flow-screen-optimization','rvtec-os-quick','rvtec-os-extra','rvtec-flow-hint','id="stopSolution"']:
 if t not in h: raise SystemExit("Validação falhou: "+t)
p.write_text(h,encoding="utf-8")
print("OK: telas de Paradas, Ordens e Apontamentos otimizadas; registros preservados.")
