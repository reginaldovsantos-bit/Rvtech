from pathlib import Path
import re
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
old='rvtecOpenMachineDetails(${Number(m.id)})'
new='rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})'
if old in s: s=s.replace(old,new,1)
elif new not in s: raise SystemExit('Não encontrei a chamada real rvtecOpenMachineDetails no cartão de máquina.')
for fn in ('rvtecRotateDashboardOrderAlert','rvtecRotateAttendanceMachineNumber'):
    pattern=rf'setInterval\(\s*{fn}\s*,\s*\d+\s*\)'
    if not re.search(pattern,s): raise SystemExit(f'Temporizador de {fn} não encontrado.')
    s=re.sub(pattern,f'setInterval({fn},10000)',s)
old_panel='<div class="panel"><h3>Acesso rápido</h3><div class="actions"><button class="primary" onclick="tab(\'paradas\')">＋ Registrar parada</button><button class="secondary" onclick="tab(\'ordens\')">＋ Nova ordem</button><button class="secondary" onclick="tab(\'maquinas\')">＋ Cadastrar máquina</button></div></div>'
new_panel='<div class="panel" id="rvtecHomeMaintenanceEntry"><h3>Manutenção</h3><div class="actions"><button class="primary" type="button" onclick="tab(\'apontamentos\')">＋ Iniciar / acompanhar manutenção</button><button class="secondary" type="button" onclick="tab(\'paradas\')">＋ Registrar parada</button><button class="secondary" type="button" onclick="tab(\'ordens\')">＋ Nova ordem</button><button class="secondary" type="button" onclick="tab(\'maquinas\')">＋ Máquinas</button></div><small class="muted">O atendimento e o encerramento continuam no Apontamento Técnico oficial, sem criar OS duplicada.</small></div>'
if old_panel in s: s=s.replace(old_panel,new_panel,1)
elif 'id="rvtecHomeMaintenanceEntry"' not in s: raise SystemExit('Bloco Acesso rápido original não encontrado.')
p.write_text(s,encoding='utf-8')
print('OK: IDs de máquina preservados, rotação 10s e atalho seguro para Apontamentos.')