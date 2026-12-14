from pathlib import Path
import sys

p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('app/src/main/assets/index.html')
s = p.read_text(encoding='utf-8')

old = '<div class="rvtec-machine-kpi"><span>Paradas registradas</span><strong>${v.stops.length}</strong></div>'
new = '<div class="rvtec-machine-kpi${v.stops.length>0?\' rvtec-stops-registered-alert\':\'\'}"><span>Paradas registradas</span><strong>${v.stops.length}</strong></div>'

if s.count(old) != 1:
    raise SystemExit(f'Esperado 1 card Paradas registradas; encontrado {s.count(old)}')

css = """
/* RVTEC 1.8.7 — alerta somente no KPI Paradas registradas da ficha da máquina */
@keyframes rvtecRegisteredStopsBlink{0%,49%{background:#c62828;color:#fff;border-color:#b71c1c;box-shadow:0 0 0 2px #ffcdd2,0 0 18px rgba(198,40,40,.45)}50%,100%{background:#fff0f0;color:#8f1d1d;border-color:#c62828;box-shadow:0 0 0 1px #c62828}}
.rvtec-machine-kpi.rvtec-stops-registered-alert{animation:rvtecRegisteredStopsBlink 1s steps(2,start) infinite}
.rvtec-machine-kpi.rvtec-stops-registered-alert span,.rvtec-machine-kpi.rvtec-stops-registered-alert strong{color:inherit!important}
"""

if 'rvtecRegisteredStopsBlink' not in s:
    pos = s.rfind('</style>')
    if pos < 0:
        raise SystemExit('Tag </style> não encontrada')
    s = s[:pos] + css + s[pos:]

s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')
print('OK: KPI Paradas registradas pisca apenas quando o total é maior que zero.')
