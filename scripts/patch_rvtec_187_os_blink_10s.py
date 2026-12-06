from pathlib import Path
import re

path = Path("app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")

needle = "const cls=open?(ack?'rvtec-os-fixed':'rvtec-os-alert'):'';"
replacement = """const openedAt=new Date(o.created||Date.now()).getTime();
  const elapsedSinceOpen=Math.max(0,Date.now()-(Number.isFinite(openedAt)?openedAt:Date.now()));
  const blinkRemaining=Math.max(0,10000-elapsedSinceOpen);
  const cls=!open?'rvtec-os-green':ack?'rvtec-os-yellow':('rvtec-os-alert'+(blinkRemaining>0?' rvtec-os-blink-10s':''));
  const blinkStyle=(!open||ack||blinkRemaining<=0)?'':` style="--rvtec-os-blink-delay:-${Math.min(10000,elapsedSinceOpen)}ms"`;"""
if html.count(needle) != 1:
    raise SystemExit(f"Esperava exatamente 1 ponto de renderização da OS; encontrados: {html.count(needle)}")
html = html.replace(needle, replacement, 1)

needle2 = '<div class="item ${cls} rvtec-os-collapsed" id="rvtec-os-${o.id}">'
replacement2 = '<div class="item ${cls} rvtec-os-collapsed" id="rvtec-os-${o.id}"${blinkStyle}>'
if html.count(needle2) != 1:
    raise SystemExit(f"Esperava exatamente 1 cartão de OS; encontrados: {html.count(needle2)}")
html = html.replace(needle2, replacement2, 1)

needle3 = "<br>Prioridade: ${esc(o.priority)} • Área: ${esc(o.area||'Não definida')} • ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}<br>${open?'Parada/aberta há: '+elapsed:'Duração: '+elapsed} • ${esc(o.assignee||'Aguardando aceite')}"
replacement3 = """<br>Máquina: ${esc(mname(o.machine))} • Especialidade: ${esc(o.specialtyAtAcceptance||o.specialty||o.area||'Não informada')}<br>Atendimento: ${ack?'Técnico aceitou':'Aguardando técnico'} • Técnico: ${esc(o.technician||o.assignee||'Aguardando aceite')}<br>Prioridade: ${esc(o.priority)} • Turno: ${esc(o.shift||rvtecShiftAt(o.created||new Date().toISOString()))}<br>${open?'Aberta há: '+elapsed:'Duração: '+elapsed}"""
if html.count(needle3) != 1:
    raise SystemExit(f"Esperava exatamente 1 linha de detalhes da OS; encontrados: {html.count(needle3)}")
html = html.replace(needle3, replacement3, 1)

style = """
/* RVTEC 1.8.7 — estado individual da OS: vermelho por 10s, amarelo ao aceitar, verde ao concluir */
.rvtec-os-alert{border:2px solid #dc2626!important;background:#fff5f5!important;animation:none!important}
.rvtec-os-alert.rvtec-os-blink-10s{animation:rvtecOsBlinkOnce 1s steps(2,start) 10 both!important;animation-delay:var(--rvtec-os-blink-delay,0ms)!important}
@keyframes rvtecOsBlinkOnce{0%,100%{background:#b91c1c!important;color:#fff!important;border-color:#7f1d1d!important;box-shadow:0 0 0 3px #fecaca!important}50%{background:#fff!important;color:#991b1b!important;border-color:#b91c1c!important;box-shadow:0 0 0 3px #b91c1c!important}}
.rvtec-os-yellow{border:2px solid #d49b00!important;background:#fff2bf!important;color:#684900!important;animation:none!important}
.rvtec-os-yellow .rvtec-alert-dot{background:#d49b00!important;animation:none!important}
.rvtec-os-green{border:2px solid #16834b!important;background:#eaf7ef!important;color:#16633d!important;animation:none!important}
.rvtec-os-green .rvtec-alert-dot{display:none!important}
.rvtec-os-card-fields{font-size:13px;line-height:1.5}
"""
if "RVTEC 1.8.7 — estado individual da OS" not in html:
    pos = html.lower().rfind("</style>")
    if pos < 0:
        raise SystemExit("Nenhum bloco style encontrado.")
    html = html[:pos] + style + "\n" + html[pos:]

if "rvtecOsBlinkOnce" not in html or "rvtec-os-yellow" not in html or "rvtec-os-green" not in html:
    raise SystemExit("Falha na verificação pós-patch.")

# RVTEC 1.8.7 — ajuste responsivo do painel inicial para celulares
dashboard_css = """
/* Ajuste restrito ao Painel Geral: grade estável e cartões proporcionais em telas pequenas. */
#inicio, #inicio *{min-width:0}
#inicio .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;align-items:stretch}
#inicio .stat{min-width:0;min-height:clamp(118px,30vw,148px);height:100%;padding:clamp(10px,3vw,15px);margin-bottom:0;display:flex;flex-direction:column;justify-content:flex-start;overflow:hidden}
#inicio .stat span{font-size:clamp(11px,3.1vw,13px);line-height:1.3;overflow-wrap:anywhere}
#inicio .stat strong{font-size:clamp(23px,6vw,29px);line-height:1.12;margin-top:clamp(8px,2.2vw,12px);overflow-wrap:anywhere}
#inicio .panel{max-width:100%;overflow-wrap:anywhere}
#inicio .actions{gap:8px}
#inicio .actions button{max-width:100%;white-space:normal}
@media(max-width:380px){
  #inicio .grid{gap:8px}
  #inicio .stat{min-height:112px;padding:9px}
  #inicio .stat span{font-size:11px}
  #inicio .stat strong{font-size:23px}
}
@media(min-width:650px){
  #inicio .grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
"""
if "RVTEC 1.8.7 — ajuste responsivo do painel inicial" not in html:
    pos = html.lower().rfind("</style>")
    if pos < 0:
        raise SystemExit("Nenhum bloco style encontrado para o ajuste responsivo.")
    html = html[:pos] + dashboard_css + "\\n" + html[pos:]
if "#inicio .stat{min-width:0;min-height:clamp(118px,30vw,148px)" not in html:
    raise SystemExit("Falha na verificação do ajuste responsivo do painel.")

path.write_text(html, encoding="utf-8")
print("OK: OS pisca em vermelho por até 10s desde a abertura; aceite amarelo; conclusão verde.")
