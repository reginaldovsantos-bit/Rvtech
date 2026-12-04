from pathlib import Path
import re

source = Path("RVTEC_1.5.9.html")
target = Path("RVTEC_Android/app/src/main/assets/index.html")
original = source.read_text(encoding="utf-8")
current = target.read_text(encoding="utf-8")

match = re.search(r"<style>([\\s\\S]*?)</style>", original, re.I)
if not match:
    raise SystemExit("CSS original da 1.5.9 não encontrado.")
css = match.group(1).strip()
style_id = "rvtec-original-159-visual-base"
if f'id="{style_id}"' in current:
    raise SystemExit("A base visual original já foi aplicada.")

style = f'<style id="{style_id}">\\n{css}\\n</style>\\n'
# Inserir antes dos estilos incrementais da versão atual: preserva overrides
# específicos de módulos, IA e estados das telas.
anchor = "</head>"
if anchor not in current:
    raise SystemExit("</head> não encontrado no HTML Android.")
current = current.replace(anchor, style + anchor, 1)
target.write_text(current, encoding="utf-8")
print(f"CSS 1.5.9 aplicado: {len(css)} caracteres")
