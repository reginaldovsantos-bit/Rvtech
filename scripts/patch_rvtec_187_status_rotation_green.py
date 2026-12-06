from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
# Status semantics: red = EM MANUTENÇÃO; yellow = ATENDIMENTO; green = LIBERADA.
repls=[
("if(activeOrder)return {key:'yellow',label:'EM MANUTENÇÃO'};","if(activeOrder)return {key:'yellow',label:'ATENDIMENTO'};"),
("?{key:'yellow',label:'EM MANUTENÇÃO'}:{key:'red',label:'AGUARDANDO ATENDIMENTO'};","?{key:'yellow',label:'ATENDIMENTO'}:{key:'red',label:'EM MANUTENÇÃO'};"),
("counts.yellow} em manutenção</span>","counts.yellow} em atendimento</span>"),
("machineState.key==='yellow'?'EM MANUTENÇÃO':machineState.key==='green'?'LIBERADA':'AGUARDANDO ATENDIMENTO'","machineState.key==='yellow'?'ATENDIMENTO':machineState.key==='green'?'LIBERADA':'EM MANUTENÇÃO'"),
("<span>🟢 ${counts.green} operação</span><span>🟡 ${counts.yellow} em manutenção</span><span>🔴 ${counts.red} parada</span>","<span>🟢 ${counts.green} liberadas</span><span>🟡 ${counts.yellow} atendimento</span><span>🔴 ${counts.red} em manutenção</span>"),
]
for old,new in repls:
 c=s.count(old)
 if c!=1: raise SystemExit(f'Esperado 1 ocorrência, achei {c}: {old[:100]}')
 s=s.replace(old,new,1)
# Entire red stop card pulses, not just its badge; preserve yellow/green static.
old='.rvtec-stop-card.rvtec-stop-red{background:#fff0f0;border-color:#c62828}'
new='.rvtec-stop-card.rvtec-stop-red{background:#fff0f0;border-color:#c62828;animation:rvtecStopCardBlink 1s ease-in-out infinite}'
if s.count(old)!=1: raise SystemExit('CSS do cartão vermelho não encontrado unicamente')
s=s.replace(old,new,1)
old='@keyframes rvtecStopBlink{0%,100%{opacity:1}50%{opacity:.42}}'
new='@keyframes rvtecStopBlink{0%,100%{opacity:1}50%{opacity:.42}}\n@keyframes rvtecStopCardBlink{0%,100%{opacity:1}50%{opacity:.38}}'
if s.count(old)!=1: raise SystemExit('Keyframe antigo não encontrado')
s=s.replace(old,new,1)
# Red machine tile should pulse the full tile quickly and distinctly.
s=s.replace('@keyframes rvtecTilePulse{0%,100%{filter:brightness(1)}50%{filter:brightness(.62)}}','@keyframes rvtecTilePulse{0%,100%{filter:brightness(1)}50%{filter:brightness(.45)}}',1)
# Rotate both red and yellow dashboards at exactly 10 seconds; remove legacy 20s/2s timers.
s=s.replace('setInterval(rvtecRotateDashboardOrderAlert,20000)','setInterval(rvtecRotateDashboardOrderAlert,10000)')
s=s.replace('setInterval(rvtecRotateAttendanceMachineNumber,2000)','setInterval(rvtecRotateAttendanceMachineNumber,10000)')
# Correct dashboard card headings and green compact summary.
s=s.replace('>EM MANUTENÇÃO</i>Máquinas em manutenção</span>','>ATENDIMENTO</i>Máquinas em atendimento</span>',1)
needle='<div id="rvtecAttendanceMachinesCard"'
attendance='<div id="rvtecAttendanceMachinesCard" class="stat dashboard-link" role="button" tabindex="0" onclick="tab(\'maquinas\')" onkeydown="if(event.key===\'Enter\'||event.key===\' \'){event.preventDefault();tab(\'maquinas\')}"><span><i class="rvtec-machine-state rvtec-state-yellow" style="display:inline-block;margin-right:6px">ATENDIMENTO</i>Máquinas em atendimento</span><strong id="sAttendanceMachines">0</strong><div id="rvtecAttendanceMachineNames" class="rvtec-stopped-machine-name" aria-live="polite"></div></div>'
if s.count(attendance)!=1: raise SystemExit('Cartão amarelo do dashboard não encontrado exatamente uma vez')
green='<div id="rvtecReleasedMachinesCard" class="stat dashboard-link" role="button" tabindex="0" onclick="tab(\'maquinas\')" onkeydown="if(event.key===\'Enter\'||event.key===\' \'){event.preventDefault();tab(\'maquinas\')}"><span><i class="rvtec-machine-state rvtec-state-green" style="display:inline-block;margin-right:6px">LIBERADA</i>Máquinas liberadas</span><strong id="sReleasedMachines">0</strong></div>'
s=s.replace(attendance,attendance+green,1)

s=s.replace("$('sAttendanceMachines').textContent=attendanceMachines.length;","$('sAttendanceMachines').textContent=attendanceMachines.length;\n$('sReleasedMachines').textContent=db.machines.filter(m=>rvtecMachineState(m.id).key==='green').length;",1)
# Yellow dashboard rotating display includes technician and specialty where stored on active OS.
old="el.textContent='Máquina nº '+numbers[rvtecAttendanceNumberIndex];"
new="""const machines=(db.machines||[]).filter(m=>rvtecMachineState(m.id).key==='yellow');
 const m=machines[rvtecAttendanceNumberIndex%Math.max(1,machines.length)];
 const order=m?rvtecStartedOrderForMachine(m.id):null;
 const tech=order?.technician||order?.assignee||order?.owner||'Técnico não informado';
 const specialty=order?.specialty||order?.area||order?.responsibleArea||'Especialidade não informada';
 el.textContent='Máquina nº '+numbers[rvtecAttendanceNumberIndex]+' • '+tech+' • '+specialty;"""
if s.count(old)!=1: raise SystemExit('Renderizador do cartão amarelo não encontrado')
s=s.replace(old,new,1)
p.write_text(s,encoding='utf-8')
print('OK: estados corrigidos, cartão vermelho inteiro piscando, rotação 10s e painel verde compacto.')
