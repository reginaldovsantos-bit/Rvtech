#!/usr/bin/env python3
"""Remove Google Gemini/Hydrogen and its obsolete Firebase AI Logic bridge from RVTEC."""
from pathlib import Path
import re

root = Path(".")
java_path = root / "app/src/main/java/com/rvtec/manutencao/MainActivity.java"
gradle_path = root / "app/build.gradle"
validator_path = root / "scripts/validate_rvtec.py"
html_path = root / "app/src/main/assets/index.html"

def remove_method(src: str, signature: str) -> str:
    start = src.find(signature)
    if start < 0:
        return src
    brace = src.find("{", start)
    if brace < 0:
        raise SystemExit(f"Bloco sem abertura: {signature}")
    depth = 0
    in_string = None
    escaped = False
    for i in range(brace, len(src)):
        ch = src[i]
        if in_string:
            if escaped: escaped = False
            elif ch == "\\": escaped = True
            elif ch == in_string: in_string = None
            continue
        if ch in ("'", '"'): in_string = ch
        elif ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                while end < len(src) and src[end] in "\r\n": end += 1
                return src[:start] + src[end:]
    raise SystemExit(f"Bloco sem fechamento: {signature}")

java = java_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")
validator = validator_path.read_text(encoding="utf-8")
html = html_path.read_text(encoding="utf-8")

# Keep Firebase initialization, Auth/Firestore (web), and App Check. Remove Firebase AI Logic.
for line in [
    "import com.google.firebase.ai.FirebaseAI;\n",
    "import com.google.firebase.ai.GenerativeModel;\n",
    "import com.google.firebase.ai.java.GenerativeModelFutures;\n",
    "import com.google.firebase.ai.type.GenerativeBackend;\n",
    "import com.google.firebase.ai.type.Content;\n",
    "import com.google.firebase.ai.type.GenerateContentResponse;\n",
    "import com.google.common.util.concurrent.FutureCallback;\n",
    "import com.google.common.util.concurrent.Futures;\n",
    "import com.google.common.util.concurrent.ListenableFuture;\n",
    "import com.google.common.util.concurrent.MoreExecutors;\n",
]:
    java = java.replace(line, "")
java = java.replace("    private GenerativeModelFutures gemini;\n", "")
java = java.replace('            GenerativeModel model = FirebaseAI.getInstance(app, GenerativeBackend.googleAI())\n                    .generativeModel("gemini-4-hydrogen");\n            gemini = GenerativeModelFutures.from(model);\n', "")
java = java.replace('new GeminiBridge()', 'new NativeBridge()')
# Retain only the native photo picker and App Check token bridge methods.
class_start = java.find("    private class GeminiBridge {")
class_end = java.find("\n    }\n\n    private void sendAppCheckTokenResult", class_start)
if class_start < 0 or class_end < 0:
    raise SystemExit("Não foi possível localizar a ponte nativa antiga.")
old_class = java[class_start:class_end + len("\n    }")]
choose_start = old_class.find("        @JavascriptInterface\n        public void choosePhoto(")
choose_end = old_class.find("\n\n        @JavascriptInterface\n        public void identifyPhoto(", choose_start)
check_start = old_class.find("        @JavascriptInterface\n        public void getAppCheckToken(")
check_end = old_class.find("\n\n        @JavascriptInterface\n        public void ask(", check_start)
if min(choose_start, choose_end, check_start, check_end) < 0:
    raise SystemExit("Não foi possível preservar câmera/galeria e App Check.")
choose_method = old_class[choose_start:choose_end]
check_method = old_class[check_start:check_end]
new_class = "    private class NativeBridge {\n" + choose_method + "\n\n" + check_method + "\n    }"
java = java[:class_start] + new_class + java[class_end + len("\n    }"):]
# Delete obsolete callbacks to Firebase Gemini; no AI methods remain in the Android bridge.
java = re.sub(r"    private void sendPartResult\(.*?\n    }\n\n", "", java, count=1, flags=re.S)
java = re.sub(r"    private void sendResult\(.*?\n    }\n\n", "", java, count=1, flags=re.S)
if "gemini" in java.lower() or "FirebaseAI" in java or "GenerativeModel" in java:
    raise SystemExit("Ainda existe referência nativa ao Gemini/Firebase AI Logic.")
if "getAppCheckToken" not in java or "choosePhoto" not in java:
    raise SystemExit("A ponte perdeu funções necessárias de App Check ou câmera/galeria.")
java_path.write_text(java, encoding="utf-8")

gradle = gradle.replace("    implementation 'com.google.firebase:firebase-ai'\n", "")
gradle = gradle.replace("    implementation 'com.google.guava:guava:31.0.1-android'\n", "")
gradle = gradle.replace("    implementation 'org.reactivestreams:reactive-streams:1.0.4'\n", "")
if "firebase-ai" in gradle.lower():
    raise SystemExit("Dependência Firebase AI Logic ainda presente.")
gradle_path.write_text(gradle, encoding="utf-8")

# Ensure only the two NVIDIA models remain selectable; no Google Hydrogen model.
if "google/gemini-hydrogen-latest" in html:
    html = html.replace('"google/gemini-hydrogen-latest",', "")
    html = html.replace(',"google/gemini-hydrogen-latest"', "")
    html_path.write_text(html, encoding="utf-8")
if "google/gemini-hydrogen-latest" in html:
    raise SystemExit("Gemini Hydrogen ainda consta na lista OpenRouter.")

# Update source validation to assert the retired provider is absent.
validator = validator.replace(
    '"Gemini Hydrogen": "google/gemini-hydrogen-latest" in html,',
    '"Gemini Hydrogen removido": "google/gemini-hydrogen-latest" not in html,'
)
validator = validator.replace(
    '"Firebase native Gemini bridge": "RVTECNative" in java and "RVTECNative.ask" in html,',
    '"Firebase AI Logic removido": "firebase-ai" not in gradle.lower() and "FirebaseAI" not in java and "GenerativeModel" not in java,'
)
validator = validator.replace(
    '"Nemotron Super VL": "nvidia/nemotron-3.5-super-vl:free" in html,',
    '"Nemotron Super VL": "nvidia/nemotron-3.5-super-vl:free" in html,\n    "Somente dois modelos NVIDIA": html.count("nvidia/nemotron-") >= 2 and "google/gemini-" not in html,'
)
validator_path.write_text(validator, encoding="utf-8")

print("OK: Hydrogen/Gemini nativo removido; OpenRouter e Firebase App Check preservados.")
