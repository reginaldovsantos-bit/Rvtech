\
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
html_path = root / "app/src/main/assets/index.html"
java_path = root / "app/src/main/java/com/rvtec/manutencao/MainActivity.java"
gradle_path = root / "app/build.gradle"
manifest_path = root / "app/src/main/AndroidManifest.xml"

for p in (html_path, java_path, gradle_path, manifest_path):
    if not p.is_file():
        raise SystemExit(f"Arquivo obrigatório ausente: {p.relative_to(root)}")

gradle = gradle_path.read_text(encoding="utf-8")
manifest = ET.parse(manifest_path).getroot()
html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")

checks = {
    "applicationId": "applicationId 'com.rvtec.manutencao'" in gradle,
    "versionCode 187": "versionCode 187" in gradle,
    "versionName 1.8.7": "versionName '1.8.7'" in gradle,
    "OpenRouter Worker": "rvtec-openrouter.reginaldovsantos.workers.dev" in html,
    "OpenRouter /models": 'request("/models")' in html,
    "OpenRouter /chat": 'request("/chat"' in html,
    "Nemotron Ultra": "nvidia/nemotron-3-ultra-550b-a55b:free" in html,
    "Gemini Hydrogen": "google/gemini-hydrogen-latest" in html,
    "Nemotron Super VL": "nvidia/nemotron-3.5-super-vl:free" in html,
    "Firebase native Gemini bridge": "RVTECNative" in java and "RVTECNative.ask" in html,
    "Firebase Auth SDK loaded": "firebase-auth-compat.js" in html,
    "Firebase Firestore SDK loaded": "firebase-firestore-compat.js" in html,
    "Firebase config populated": "apiKey:'AIzaSy" in html and "authDomain:'rvtech-cfd2e.firebaseapp.com'" in html,
    "Preview limited to browser without native bridge": "window.RVTEC_HTML_PREVIEW=!RVTEC_NATIVE_FIREBASE" in html,
    "Native App Check provider connected": "getAppCheckToken(id)" in html and "rvtecAppCheckNativeResult" in html,
    "Internet permission": any(
        e.tag.endswith("uses-permission") and
        e.attrib.get("{http://schemas.android.com/apk/res/android}name") == "android.permission.INTERNET"
        for e in manifest
    ),
}
for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'}: {name}")
if not all(checks.values()):
    raise SystemExit("Validação RVTEC falhou.")