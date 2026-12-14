from pathlib import Path
import sys

p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('app/src/main/assets/index.html')
s = p.read_text(encoding='utf-8')
replacements = {
    "if(activeOrder)return {key:'yellow',label:'ATENDIMENTO'};": "if(activeOrder)return {key:'yellow',label:'EM MANUTENÇÃO'};",
    "{key:'yellow',label:'ATENDIMENTO'}:{key:'red',label:'PARADA'};": "{key:'yellow',label:'EM MANUTENÇÃO'}:{key:'red',label:'AGUARDANDO ATENDIMENTO'};",
    "<span><i class=\"rvtec-machine-state rvtec-state-yellow\" style=\"display:inline-block;margin-right:6px\">ATENDIMENTO</i>Máquinas em atendimento</span>": "<span><i class=\"rvtec-machine-state rvtec-state-yellow\" style=\"display:inline-block;margin-right:6px\">EM MANUTENÇÃO</i>Máquinas em manutenção</span>",
    "counts.yellow} atendimento</span>": "counts.yellow} em manutenção</span>",
    "machineState.key==='yellow'?'EM ATENDIMENTO':machineState.key==='green'?'LIBERADA':'AGUARDANDO TÉCNICO'": "machineState.key==='yellow'?'EM MANUTENÇÃO':machineState.key==='green'?'LIBERADA':'AGUARDANDO ATENDIMENTO'",
}
for old, new in replacements.items():
    count = s.count(old)
    if count != 1:
        raise SystemExit(f'Esperado exatamente 1 ocorrência de {old!r}; encontrado {count}')
    s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')
print('OK: cartões e indicadores usam Aguardando atendimento / Em manutenção / Liberada.')
