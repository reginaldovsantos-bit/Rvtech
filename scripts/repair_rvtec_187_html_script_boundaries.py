from pathlib import Path
import re

html = Path("app/src/main/assets/index.html")
s = html.read_text(encoding="utf-8")

# Remove an orphan wrapper that accidentally nested the stock script tag.
bad_wrapper = '<script>\n/* Integração antiga removida: OpenRouter é o único provedor. */\n\n\n\n\n<script id="rvtec-v158-stock-os-patch">'
good_script = '<script id="rvtec-v158-stock-os-patch">'
if bad_wrapper in s:
    s = s.replace(bad_wrapper, good_script, 1)
elif s.count(good_script) != 1:
    raise SystemExit("Estrutura do script de estoque não reconhecida; abortando correção.")

# Avoid a literal nested <script> token inside the QR-print JavaScript string.
bad_print = "<scr'+'ipt>window.onload=function(){window.print()}<\\/scr'+'ipt>"
if bad_print in s:
    s = s.replace(bad_print, "", 1)
    anchor = "if(!w)return alert('Permita a abertura de janela para imprimir o QR Code.');w.document.write("
    replacement = "if(!w)return alert('Permita a abertura de janela para imprimir o QR Code.');w.onload=function(){w.print()};w.document.write("
    if anchor not in s:
        raise SystemExit("Ponto de impressão do QR Code não encontrado.")
    s = s.replace(anchor, replacement, 1)
elif "w.onload=function(){w.print()}" not in s:
    raise SystemExit("Código de impressão QR não reconhecido; abortando correção.")

# The HTML string must remain on one JavaScript line (no literal newline in quotes).
pattern = r"(function rvtecPrintMachineQr\(\).*?rvtecMachineDossierEscape\(m\.id\)\+'</p>)\s*(</body></html>'\);w\.document\.close\(\);\})"
m = re.search(pattern, s, re.S)
if m:
    s = s[:m.start()] + m.group(1) + m.group(2) + s[m.end():]
elif "rvtecPrintMachineQr" not in s:
    raise SystemExit("Função de impressão QR não encontrada.")

html.write_text(s, encoding="utf-8")
print("OK: wrapper de estoque removido e impressão do QR corrigida.")
