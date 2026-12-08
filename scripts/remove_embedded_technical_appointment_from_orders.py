from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
html = p.read_text(encoding="utf-8")

# Remove only the embedded technical-appointment summary and its shortcut
# from OS cards. The Apontamentos tab and its shared OS lifecycle stay intact.
html, summary_count = re.subn(
    r'\s*<div class="rvtec-pointing-summary"[^>]*>.*?</div>',
    '',
    html,
    count=1,
    flags=re.S,
)
button_pattern = r'\$\{open\?\`<button class="primary" onclick="tab\(\'apontamentos\'\);setTimeout\(\(\)=>document\.getElementById\(\'rvtec-ap-\$\{o\.id\}\'\)\?\.scrollIntoView\(\{behavior:\'smooth\',block:\'start\'\}\),80\)">Abrir apontamento técnico</button>\`:\'\'\}'
html, button_count = re.subn(button_pattern, "''", html, count=1)

if summary_count != 1:
    raise SystemExit(f"Resumo embutido da OS não localizado (removidos: {summary_count}).")
if button_count != 1:
    raise SystemExit(f"Atalho para apontamento dentro da OS não localizado (removidos: {button_count}).")
if 'id="apontamentos"' not in html or 'rvtec-ap-' not in html:
    raise SystemExit("A aba Apontamentos ou os registros compartilhados não foram encontrados.")
if 'rvtec-pointing-summary' in html or 'Abrir apontamento técnico' in html:
    raise SystemExit("O bloco/atalho de apontamento ainda aparece nos cartões de OS.")

p.write_text(html, encoding="utf-8")
print("OK: removidos resumo e atalho de apontamento dos cartões OS; aba Apontamentos preservada.")
