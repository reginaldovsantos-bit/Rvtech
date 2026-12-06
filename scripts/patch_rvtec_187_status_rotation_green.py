from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
# Dashboard labels and machine card labels: red=EM MANUTENÇÃO, yellow=ATENDIMENTO, green=LIBERADA.
pairs=[
("if(activeOrder)return {key:'yellow',label:'EM MANUTENÇÃO'};","if(activeOrder)return {key:'yellow',label:'ATENDIMENTO'};"),
("{key:'yellow',label:'EM MANUTENÇÃO'}:{key:'red',label:'AGUARDANDO ATENDIMENTO'};","{key:'yellow',label:'ATENDIMENTO'}:{key:'red',label:'EM MANUTENÇÃO'};"),
("machineState.key==='yellow'?'EM MANUTENÇÃO':machineState.key==='green'?'LIBERADA':'AGUARDANDO ATENDIMENTO'","machineState.key==='yellow'?'ATENDIMENTO':machineState.key==='green'?'LIBERADA':'EM MANUTENÇÃO'"),
(">EM MANUTENÇÃO</i>Máquinas em manutenção</span>",">ATENDIMENTO</i>Máquinas em atendimento</span>"),
]
for old,new in pairs:
    n=s.count(old)
    if n:
        s=s.replace(old,new,1)
# Keep all three status cards full-size; red pulses the whole card, yellow/green remain solid.
css='''\n/* RVTEC 1.8.7 — cartões completos por estado */\n.rvtec-stop-card.rvtec-stop-red{background:#c62828!important;border:2px solid #8f1515!important;color:#fff!important;animation:rvtecWholeRedPulse 1s ease-in-out infinite!important}\n.rvtec-stop-card.rvtec-stop-red .rvtec-stop-state{background:#8f1515!important;color:#fff!important;animation:none!important}\n.rvtec-stop-card.rvtec-stop-yellow{background:#f2c230!important;border:2px solid #bd8b00!important;color:#302400!important;animation:none!important}\n.rvtec-stop-card.rvtec-stop-yellow .rvtec-stop-state{background:#d49b00!important;color:#fff!important;animation:none!important}\n.rvtec-stop-card.rvtec-stop-green{background:#16834b!important;border:2px solid #0d6337!important;color:#fff!important;animation:none!important}\n.rvtec-stop-card.rvtec-stop-green .rvtec-stop-state{background:#0d6337!important;color:#fff!important;animation:none!important}\n@keyframes rvtecWholeRedPulse{0%,100%{filter:brightness(1)}50%{filter:brightness(.55)}}\n.rvtec-machine-tile.rvtec-state-red{animation:rvtecWholeRedPulse 1s ease-in-out infinite!important}\n.rvtec-machine-tile.rvtec-state-yellow,.rvtec-machine-tile.rvtec-state-green{animation:none!important}\n'''
if 'RVTEC 1.8.7 — cartões completos por estado' not in s:
    if '</style>' not in s: raise SystemExit('CSS principal não encontrado')
    s=s.replace('</style>',css+'\n</style>',1)
# Ensure the dashboard count card colors match each state without reducing the green card to a text-only strip.
for selector,rule in [
('#rvtecStoppedMachinesCard','background:#c62828!important;border:2px solid #8f1515!important;color:#fff!important;animation:rvtecWholeRedPulse 1s ease-in-out infinite!important'),
('#rvtecAttendanceMachinesCard','background:#f2c230!important;border:2px solid #bd8b00!important;color:#302400!important'),
('#rvtecMachinesOperatingCard','background:#16834b!important;border:2px solid #0d6337!important;color:#fff!important')]:
    s+=f'\n<style id="{selector[1:]}-full-status"> {selector}{{{rule}}} </style>\n'
# Change both dashboard rotation intervals to 10 seconds.
s=s.replace('setInterval(rvtecRotateDashboardOrderAlert,20000)','setInterval(rvtecRotateDashboardOrderAlert,10000)')
s=s.replace('setInterval(rvtecRotateAttendanceMachineNumber,2000)','setInterval(rvtecRotateAttendanceMachineNumber,10000)')
# Also normalize any alternate interval spellings that target these exact functions.
s=s.replace('setInterval(rvtecRotateDashboardOrderAlert, 20000)','setInterval(rvtecRotateDashboardOrderAlert,10000)')
s=s.replace('setInterval(rvtecRotateAttendanceMachineNumber, 2000)','setInterval(rvtecRotateAttendanceMachineNumber,10000)')
# Do not create a compact green summary: keep the existing full green machine card.
if 'id="rvtecReleasedMachinesCard"' in s:
    raise SystemExit('Painel verde compacto inesperado já existe; interrompendo para revisão manual')
p.write_text(s,encoding='utf-8')
print('OK: nomes/cor dos três estados, cartões completos, vermelho piscando inteiro e temporizadores ajustados.')
