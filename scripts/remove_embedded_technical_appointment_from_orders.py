from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")

# Remove somente os elementos visuais embutidos no cartão da aba Ordens.
# O histórico persistido e a aba Apontamentos permanecem intactos.
html, summary_count = re.subn(
    r'<div class="rvtec-pointing-summary"[^>]*>.*?</div>',
    '',
    html,
    count=1,
    flags=re.S,
)
button_pattern = r'\$\{open\?\`<button class="primary" onclick="tab\(\'apontamentos\'\);setTimeout\(\(\)=>document\.getElementById\(\'rvtec-ap-\$\{o\.id\}\'\)\?\.scrollIntoView\(\{behavior:\'smooth\',block:\'start\'\}\),80\)">Abrir apontamento técnico</button>\`:\'\'\}'
html, button_count = re.subn(button_pattern, "''", html, count=1)
html, history_div_count = re.subn(
    r'<div class="rvtec-os-history"[^>]*>.*?</div>',
    '',
    html,
    count=1,
    flags=re.S,
)
html, history_details_count = re.subn(
    r'<details class="rvtec-os-history"[^>]*>.*?</details>',
    '',
    html,
    count=1,
    flags=re.S,
)
history_count = history_div_count + history_details_count

if summary_count != 1:
    raise SystemExit(f"Resumo embutido da OS não localizado (removidos: {summary_count}).")
if button_count != 1:
    raise SystemExit(f"Atalho para apontamento dentro da OS não localizado (removidos: {button_count}).")
if history_count != 1:
    raise SystemExit(f"Histórico expansível do cartão OS não localizado (removidos: {history_count}).")
if 'id="apontamentos"' not in html or 'rvtec-ap-' not in html:
    raise SystemExit("A aba Apontamentos ou os registros compartilhados não foram encontrados.")
if 'rvtec-pointing-summary' in html or 'Abrir apontamento técnico' in html or 'class="rvtec-os-history"' in html:
    raise SystemExit("Ainda existe bloco de apontamento ou histórico nos cartões de OS.")

p.write_text(html, encoding="utf-8")
print("OK: removidos resumo, atalho e histórico expansível dos cartões OS; dados e aba Apontamentos preservados.")
