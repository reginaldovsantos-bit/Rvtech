from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")

start = html.find("function rvtecRenderOrders(){")
end = html.find("async function rvtecSubmitRequest(){", start)
if start < 0 or end < 0:
    raise SystemExit("Renderizador da aba ORDENS não localizado; sem alterações.")

orders = html[start:end]

patterns = {
    "quadro de apontamento": r'<div class="rvtec-pointing-summary"\b[^>]*>.*?</div>',
    "botão Abrir apontamento técnico": r'<button\b[^>]*>\s*Abrir apontamento técnico\s*</button>',
    "histórico da OS": r'<details class="rvtec-os-history"\b[^>]*>.*?</details>',
}
for label, pattern in patterns.items():
    orders, count = re.subn(pattern, "", orders, count=1, flags=re.I | re.S)
    if count != 1:
        raise SystemExit(f"Esperava remover exatamente um {label}; encontrados: {count}.")

for forbidden in ['rvtec-pointing-summary', 'Abrir apontamento técnico', 'rvtec-os-history']:
    if forbidden in orders:
        raise SystemExit("Elemento permaneceu na aba ORDENS: " + forbidden)

html = html[:start] + orders + html[end:]

style = """
<style id="rvtec-order-visual-cleanup">
/* A aba ORDENS mostra apenas o resumo da OS; apontamento e histórico ficam nos módulos próprios. */
#orderList .rvtec-pointing-summary,
#orderList .rvtec-os-actions,
#orderList .rvtec-os-history { display:none!important; }
</style>
"""
if 'id="rvtec-order-visual-cleanup"' not in html:
    pos = html.lower().rfind("</body>")
    if pos < 0:
        raise SystemExit("Fechamento BODY não localizado.")
    html = html[:pos] + style + "\\n" + html[pos:]

p.write_text(html, encoding="utf-8")
print("OK: removidos da aba ORDENS o quadro de apontamento, o botão de abrir apontamento e o histórico. Dados e módulo Apontamentos preservados.")
