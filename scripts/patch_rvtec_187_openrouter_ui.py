#!/usr/bin/env python3
"""Apply the RVTEC 1.8.7 OpenRouter-only conversation UI corrections. Fail closed on drift."""
from pathlib import Path
import sys

def patch(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    original = html

    replacements = {
        "<title>RVTEC 1.8.5</title>": "<title>RVTEC 1.8.7</title>",
        "Selecione um modelo para usar OpenRouter. Sem seleção, o envio usa Gemini nativo.":
            "A conversa técnica usa OpenRouter. Selecione um dos modelos disponíveis; a identificação de peças por foto continua usando Gemini.",
        "// Assistente IA RVTEC: chamada direta via Firebase AI Logic + Gemini Developer API.":
            "// Conversa técnica RVTEC via OpenRouter. Gemini nativo permanece apenas nos recursos específicos de imagem.",
        "$('aiStatus').textContent='Consultando Gemini…';":
            "$('aiStatus').textContent='Preparando consulta OpenRouter…';",
        "throw new Error('O Gemini não retornou resposta.');":
            "throw new Error('A IA não retornou resposta.');",
        "$('aiStatus').textContent='Resposta recebida pelo Gemini.';":
            "$('aiStatus').textContent='Resposta recebida pela IA.';",
    }
    for old, new in replacements.items():
        if old not in html:
            raise SystemExit(f"ERRO: trecho obrigatório não encontrado em {path}: {old[:100]}")
        html = html.replace(old, new)

    # The capture-phase OpenRouter handler owns the chat send button. This guard
    # prevents the legacy Gemini chat function from becoming a silent fallback
    # if the OpenRouter handler is not installed. Photo identification is untouched.
    start = "async function rvtecAskAI(){"
    end = "\n\nlet rvtecSelectedPhoto="
    a = html.find(start)
    b = html.find(end, a)
    if a < 0 or b < 0:
        raise SystemExit("ERRO: não foi possível localizar o limite da função rvtecAskAI.")
    html = html[:a] + """async function rvtecAskAI(){
 const status=$('aiStatus');
 if(status)status.textContent='A conversa técnica utiliza OpenRouter. Aguarde o carregamento dos modelos e envie novamente.';
}""" + html[b:]

    if html == original:
        raise SystemExit("ERRO: nenhuma alteração aplicada.")
    if "<title>RVTEC 1.8.7</title>" not in html:
        raise SystemExit("ERRO: título 1.8.7 não confirmado.")
    if "Sem seleção, o envio usa Gemini nativo." in html:
        raise SystemExit("ERRO: texto de fallback Gemini ainda existe.")
    if "async function rvtecAskAI(){\n const status" not in html:
        raise SystemExit("ERRO: bloqueio do fallback Gemini não confirmado.")

    path.write_text(html, encoding="utf-8")
    print(f"OK: corrigido {path} ({len(original)} -> {len(html)} caracteres)")

def main():
    if len(sys.argv) > 1:
        targets = [Path(sys.argv[1])]
    else:
        roots = [Path("app/src/main/assets"), Path("app/src/main/res/raw")]
        targets = [p / "index.html" for p in roots if (p / "index.html").is_file()]
        if not targets:
            targets = list(Path("app/src/main").rglob("index.html"))
    if len(targets) != 1:
        raise SystemExit(f"ERRO: esperado exatamente um index.html de produção; encontrados: {targets}")
    patch(targets[0])

if __name__ == "__main__":
    main()
