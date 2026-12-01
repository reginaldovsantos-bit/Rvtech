package com.rvtec.manutencao;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.content.Intent;
import android.net.Uri;
import android.widget.Toast;
import androidx.core.content.FileProvider;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;

public class MainActivity extends Activity {
  private WebView web;
  public class DocumentBridge {
    @JavascriptInterface public void openPdf() {
      runOnUiThread(() -> {
        try {
          File out = new File(getCacheDir(), "NR-12 116.pdf");
          try (InputStream in = getAssets().open("NR-12 116.pdf"); FileOutputStream fos = new FileOutputStream(out)) {
            byte[] buffer = new byte[8192]; int n; while ((n = in.read(buffer)) > 0) fos.write(buffer, 0, n);
          }
          Uri uri = FileProvider.getUriForFile(MainActivity.this, getPackageName()+".fileprovider", out);
          Intent intent = new Intent(Intent.ACTION_VIEW);
          intent.setDataAndType(uri, "application/pdf");
          intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
          startActivity(intent);
        } catch (Exception e) {
          Toast.makeText(MainActivity.this, "Falha ao abrir NR-12: " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
      });
    }
  }
  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    web = new WebView(this);
    web.getSettings().setJavaScriptEnabled(true);
    web.getSettings().setDomStorageEnabled(true);
    web.getSettings().setAllowFileAccess(true);
    web.getSettings().setAllowContentAccess(true);
    web.getSettings().setAllowFileAccessFromFileURLs(true);
    web.getSettings().setAllowUniversalAccessFromFileURLs(true);
    web.setWebChromeClient(new WebChromeClient());
    web.setWebViewClient(new WebViewClient());
    web.addJavascriptInterface(new DocumentBridge(), "RVTECDoc");
    setContentView(web);
    web.loadUrl("file:///android_asset/index.html");
  }
  @Override public void onBackPressed() { if (web != null && web.canGoBack()) web.goBack(); else super.onBackPressed(); }
}
