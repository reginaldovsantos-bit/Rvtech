from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Padrão confirmado no HTML-base 1.8.7: proteger o ID usado no onclick inline.
old = r"rvtecOpenMachineDetails\(\$\{Number\(m\.id\)\}\)"
new = r"rvtecOpenMachineDetails(\${JSON.stringify(String(m.id))})"
s, replacements = re.subn(old, lambda _: new, s, count=1)
if replacements != 1 and "rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})" not in s:
    raise SystemExit("Não foi possível proteger o ID: padrão original não localizado.")

for fn in ("rvtecRotateDashboardOrderAlert", "rvtecRotateAttendanceMachineNumber"):
    pattern = rf"setInterval\(\s*{fn}\s*,\s*\d+\s*\)"
    s = re.sub(pattern, f"setInterval({fn},10000)", s)

for forbidden in ("rvtecHomeMaintenanceEntryOpen", "rvtecHomeStartMaintenance", "rvtecHomeCloseOrder", "rvtecHomeMaintenanceEntry"):
    if forbidden in s:
        raise SystemExit("Fluxo paralelo detectado: " + forbidden)

p.write_text(s, encoding="utf-8")
print("OK: ID da máquina protegido; alternância em 10 segundos; sem fluxo paralelo.")
