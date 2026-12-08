from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Corrige somente o ID passado ao abrir a ficha da máquina.
old = 'rvtecOpenMachineDetails(${Number(m.id)})'
new = 'rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("Não encontrei o manipulador original dos cartões de máquina.")

# Mantém a alternância de máquinas no intervalo aprovado de 10 segundos.
for fn in ("rvtecRotateDashboardOrderAlert", "rvtecRotateAttendanceMachineNumber"):
    pattern = rf"setInterval\\(\\s*{fn}\\s*,\\s*\\d+\\s*\\)"
    if not re.search(pattern, s):
        raise SystemExit(f"Temporizador de {fn} não encontrado.")
    s = re.sub(pattern, f"setInterval({fn},10000)", s)

# Não criar fluxo paralelo na tela inicial: início/finalização pertencem ao Apontamento.
for forbidden in ("rvtecHomeMaintenanceEntryOpen", "rvtecHomeStartMaintenance", "rvtecHomeCloseOrder", "rvtecHomeMaintenanceEntry"):
    if forbidden in s:
        raise SystemExit("Fluxo paralelo de manutenção já está no HTML-base; interrompendo para remoção explícita.")

p.write_text(s, encoding="utf-8")
print("OK: ID da máquina seguro; alternância em 10 segundos; sem fluxo paralelo de início/finalização.")
