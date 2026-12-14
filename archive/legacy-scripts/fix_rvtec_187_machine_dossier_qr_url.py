from pathlib import Path
import sys

path = Path(sys.argv[1] if len(sys.argv) > 1 else "app/src/main/assets/index.html")
html = path.read_text(encoding="utf-8")
old = "function rvtecMachineDossierUrl(machine){return location.origin+location.pathname+'?rvtecMachine='+encodeURIComponent(String(machine.id));}"
new = "function rvtecMachineDossierUrl(machine){return 'https://reginaldovsantos-bit.github.io/Rvtech/?rvtecMachine='+encodeURIComponent(String(machine.id));}"
if old not in html:
    if new in html:
        print("OK: QR da ficha já usa URL HTTPS pública.")
        raise SystemExit(0)
    raise SystemExit("ERRO: função rvtecMachineDossierUrl não encontrada; nenhuma alteração aplicada.")
html = html.replace(old, new, 1)
path.write_text(html, encoding="utf-8")
if new not in path.read_text(encoding="utf-8"):
    raise SystemExit("ERRO: validação da URL pública do QR falhou.")
print("OK: QR da ficha técnica aponta para URL HTTPS pública do RVTEC.")
