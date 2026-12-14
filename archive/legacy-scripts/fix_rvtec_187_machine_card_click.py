from pathlib import Path
import sys

p = Path("app/src/main/assets/index.html")
if not p.is_file():
    raise SystemExit("HTML principal do RVTEC não encontrado")
s = p.read_text(encoding="utf-8")
old = 'onclick="rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})"'
new = "onclick='rvtecOpenMachineDetails(${JSON.stringify(String(m.id))})'"
if old in s:
    s = s.replace(old, new)
elif new not in s:
    raise SystemExit("Handler do cartão não encontrado; build interrompido para evitar alteração errada")
if "rvtecOpenMachineDetails(" not in s:
    raise SystemExit("Handler da ficha da máquina ausente após correção")
p.write_text(s, encoding="utf-8")
print("OK: clique dos cartões encaminha o ID da máquina à ficha individual.")
