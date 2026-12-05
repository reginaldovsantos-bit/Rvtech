from pathlib import Path
import re

path = Path("scripts/validate_rvtec.py")
if not path.is_file():
    raise SystemExit("ERRO: scripts/validate_rvtec.py não encontrado no projeto extraído.")

source = path.read_text(encoding="utf-8")
if "RVTEC_WORKER_FILE" in source:
    raise SystemExit("ERRO: validação OpenRouter já foi atualizada; não aplicar duas vezes.")

source = source.replace(
    "import xml.etree.ElementTree as ET",
    "import xml.etree.ElementTree as ET\nimport os"
)
source = source.replace(
    'java = java_path.read_text(encoding="utf-8")',
    'java = java_path.read_text(encoding="utf-8")\nworker_path = Path(os.environ.get("RVTEC_WORKER_FILE", ""))\nif not worker_path.is_file():\n    raise SystemExit("Arquivo Worker OpenRouter não encontrado para validação.")\nworker = worker_path.read_text(encoding="utf-8")'
)
source = source.replace(
    '"Nemotron Ultra": "nvidia/nemotron-3-ultra-550b-a55b:free" in html,',
    '"Runtime OpenRouter autenticado": \'id="rvtec-openrouter-165-runtime"\' in html and "onAuthStateChanged" in html,\n    "Nemotron Ultra autorizado no Worker": "nvidia/nemotron-3-ultra-550b-a55b:free" in worker,'
)
source = source.replace(
    '"Nemotron Super VL": "nvidia/nemotron-3.5-super-vl:free" in html,',
    '"Catálogo não preso a Nemotron": "const MODEL_LIMIT = 50" in worker and "nvidia/nemotron-3.5-super-vl:free" not in worker,',
)
source = source.replace(
    '"Somente dois modelos NVIDIA": html.count("nvidia/nemotron-") >= 2 and "google/gemini-" not in html,',
    '"Catálogo dinâmico de até 50 modelos": "const MODEL_LIMIT = 50" in worker and "getRvtecModels" in worker and "RVTEC_MODEL_IDS" not in worker and "google/gemini-" not in worker.lower(),'
)
if source == path.read_text(encoding="utf-8") or "RVTEC_WORKER_FILE" not in source:
    raise SystemExit("ERRO: patch do validador não foi aplicado.")
path.write_text(source, encoding="utf-8")
print("OK: validador confere os IDs no Worker real e o runtime autenticado no HTML.")
