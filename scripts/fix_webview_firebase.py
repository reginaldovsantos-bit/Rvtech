#!/usr/bin/env python3
"""Move the local RVTEC WebView to a secure appassets HTTPS origin for Firebase web SDK."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Uso: fix_webview_firebase.py PROJECT_DIR")

root = Path(sys.argv[1])
java = root / "app/src/main/java/com/rvtec/manutencao/MainActivity.java"
gradle = root / "app/build.gradle"
s = java.read_text(encoding="utf-8")

imports = "import android.webkit.WebViewClient;"
if "import androidx.webkit.WebViewAssetLoader;" not in s:
    if imports not in s:
        raise SystemExit("Import WebViewClient não encontrado.")
    s = s.replace(imports, imports + "\nimport android.webkit.WebResourceRequest;\nimport android.webkit.WebResourceResponse;\nimport androidx.webkit.WebViewAssetLoader;", 1)

old = """        webView.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, String url) {"""
new = """        final WebViewAssetLoader assetLoader = new WebViewAssetLoader.Builder()
                .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this))
                .build();
        webView.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return assetLoader.shouldInterceptRequest(request.getUrl());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, String url) {"""
if "final WebViewAssetLoader assetLoader" not in s:
    if old not in s:
        raise SystemExit("Bloco WebViewClient não encontrado; sem alteração.")
    s = s.replace(old, new, 1)

old_url = 'webView.loadUrl("file:///android_asset/index.html");'
new_url = 'webView.loadUrl("https://appassets.androidplatform.net/assets/index.html");'
if old_url in s:
    s = s.replace(old_url, new_url, 1)
elif new_url not in s:
    raise SystemExit("URL do WebView não reconhecida; sem alteração.")

g = gradle.read_text(encoding="utf-8")
if "androidx.webkit:webkit" not in g:
    g = g.replace("dependencies {", "dependencies {\n    implementation 'androidx.webkit:webkit:1.12.1'", 1)
java.write_text(s, encoding="utf-8")
gradle.write_text(g, encoding="utf-8")
print("OK: WebViewAssetLoader HTTPS aplicado; autenticação Firebase web mantida.")
