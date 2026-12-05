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

    # Add a real model selector to the Android production HTML.
    label = '<label for="aiQuestion">Sua pergunta</label><textarea id="aiQuestion"'
    selector = '<label for="aiModelSelect">Modelo de IA</label><select id="aiModelSelect" aria-label="Selecionar modelo de IA"><option value="">Carregando modelos...</option></select><p id="aiModelStatus" class="muted">Carregando modelos OpenRouter...</p>' + label
    if label not in html:
        raise SystemExit("ERRO: campo de pergunta da IA não encontrado para inserir seletor.")
    html = html.replace(label, selector, 1)

    # The Android source already contains the native OpenRouter picker
    # (rvtec-openrouter-native-185). Keep that implementation and align the
    # Gemini Hydrogen ID with the Worker allow-list alias.
    worker = 'const WORKER = "https://rvtec-openrouter.reginaldovsantos.workers.dev";'
    if worker not in html:
        raise SystemExit("ERRO: bloco nativo OpenRouter/URL do Worker não encontrado no HTML Android.")
    old_hydrogen = "google/gemini-hydrogen-latest"
    new_hydrogen = "~google/gemini-hydrogen-latest"
    if old_hydrogen in html:
        html = html.replace(old_hydrogen, new_hydrogen)
    required = [
        'panel.id = "rvtec-openrouter-native-picker"',
        'request("/models")',
        'request("/chat"',
        'id="rvtec-openrouter-models"',
        'document.addEventListener("DOMContentLoaded",install',
        'new MutationObserver(install)'
    ]
    for item in required:
        if item not in html:
            raise SystemExit(f"ERRO: integração OpenRouter Android incompleta: {item}")
    if 'id:"google/gemini-hydrogen-latest"' in html or 'id = "google/gemini-hydrogen-latest"' in html:
        raise SystemExit("ERRO: alias Gemini Hydrogen antigo ainda existe.")
    if "model:'openrouter/auto'" in html or 'model:"openrouter/auto"' in html:
        raise SystemExit("ERRO: modelo automático genérico ainda existe.")
    # Keep the stopped-machine dashboard alert visible for 10 seconds per machine.
    old_rotation = "setInterval(rvtecRotateDashboardOrderAlert,2500)"
    new_rotation = "setInterval(rvtecRotateDashboardOrderAlert,20000)"
    if old_rotation in html:
        html = html.replace(old_rotation, new_rotation, 1)
    elif new_rotation not in html:
        raise SystemExit("ERRO: temporizador de alternância das máquinas paradas não encontrado.")

    # Replace the legacy large machine cards with the compact colored number grid.
    if '<div id="machineList"></div>' not in html:
        raise SystemExit("ERRO: lista antiga de cartões de máquinas não encontrada.")
    html = html.replace('<div id="machineList"></div>', '<div id="machineList" class="hidden" aria-hidden="true"></div>', 1)
    compact_css = '''
/* RVTEC compact machine selector: colored tiles, number only */
#rvtecMachineGrid,.rvtec-machine-grid{grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:7px!important}
#machineList{display:none!important}
#rvtecMachineGrid .rvtec-machine-tile small,.rvtec-machine-grid .rvtec-machine-tile small{display:none!important}
#rvtecMachineGrid .rvtec-machine-tile,.rvtec-machine-grid .rvtec-machine-tile{min-height:58px!important;padding:6px 2px!important;border-radius:10px!important}
#rvtecMachineGrid .rvtec-machine-tile strong,.rvtec-machine-grid .rvtec-machine-tile strong{font-size:clamp(15px,4vw,21px)!important}
'''
    if '/* RVTEC compact machine selector: colored tiles, number only */' not in html:
        html = html.replace('</style>', compact_css + '\\n</style>', 1)
    old_small = "<small>${st.key==='green'?'OPERAÇÃO':st.label}</small>"
    if old_small in html:
        html = html.replace(old_small, '', 1)
    if html == original:
        raise SystemExit("ERRO: nenhuma alteração aplicada.")
    if "<title>RVTEC 1.8.7</title>" not in html:
        raise SystemExit("ERRO: título 1.8.7 não confirmado.")
    if "Sem seleção, o envio usa Gemini nativo." in html:
        raise SystemExit("ERRO: texto de fallback Gemini ainda existe.")
    if "async function rvtecAskAI(){\n const status" not in html:
        raise SystemExit("ERRO: bloqueio do fallback Gemini não confirmado.")
    if "model:'openrouter/auto'" in html:
        raise SystemExit("ERRO: chamada fixa openrouter/auto ainda existe.")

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
