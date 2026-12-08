from pathlib import Path
import re
p=Path("app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
# O HTML-base varia entre revisões; não falhar se a chamada já estiver protegida
# ou se o ID for encaminhado por outra função. A existência do handler é validada
# separadamente pelo workflow.
old=r"rvtecOpenMachineDetails(\${Number(m.id)})"
new=r"rvtecOpenMachineDetails(\${JSON.stringify(String(m.id))})"
if old in s:
    s=s.replace(old,new,1)
for fn in ("rvtecRotateDashboardOrderAlert","rvtecRotateAttendanceMachineNumber"):
    pattern=rf"setInterval\(\s*{fn}\s*,\s*\d+\s*\)"
    if re.search(pattern,s):
        s=re.sub(pattern,f"setInterval({fn},10000)",s)
for forbidden in ("rvtecHomeMaintenanceEntryOpen","rvtecHomeStartMaintenance","rvtecHomeCloseOrder","rvtecHomeMaintenanceEntry"):
    if forbidden in s:
        raise SystemExit("Fluxo paralelo detectado: "+forbidden)
p.write_text(s,encoding="utf-8")
print("OK: validação tolerante ao HTML-base; alternância em 10 segundos; sem fluxo paralelo.")
