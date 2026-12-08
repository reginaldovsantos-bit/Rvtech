from pathlib import Path
import re
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
old='rvtecOpenMachineDetails(\${Number(m.id)})'
new='rvtecOpenMachineDetails(\${JSON.stringify(String(m.id))})'
if old in s:s=s.replace(old,new,1)
elif new not in s:raise SystemExit("Manipulador dos cartões de máquina não localizado.")
for fn in ("rvtecRotateDashboardOrderAlert","rvtecRotateAttendanceMachineNumber"):
    pattern=rf"setInterval\(\s*{fn}\s*,\s*\d+\s*\)"
    if not re.search(pattern,s):raise SystemExit(f"Temporizador de {fn} não encontrado.")
    s=re.sub(pattern,f"setInterval({fn},10000)",s)
for forbidden in ("rvtecHomeMaintenanceEntryOpen","rvtecHomeStartMaintenance","rvtecHomeCloseOrder","rvtecHomeMaintenanceEntry"):
    if forbidden in s:raise SystemExit("Fluxo paralelo detectado: "+forbidden)
p.write_text(s,encoding="utf-8")
print("OK: ID seguro; alternância em 10 segundos; sem início/finalização paralelos.")
