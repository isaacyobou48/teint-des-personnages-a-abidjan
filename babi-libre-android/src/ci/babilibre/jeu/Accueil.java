/* Babi Libre — application Android : une seule page, le jeu, lue dans l’application elle-même. */
package ci.babilibre.jeu;

import android.app.Activity;
import android.content.res.AssetManager;
import android.os.Bundle;
import android.os.SystemClock;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.TextView;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Pattern;

public class Accueil extends Activity {
  static final String HOTE = "babi.local", PAGE = "https://" + HOTE + "/index.html?poche=";
  static final String CSP = "default-src 'none'; script-src 'self'; worker-src blob:; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; font-src 'self'; connect-src 'self' blob:; media-src blob: data:; manifest-src 'self'; frame-src https://www.youtube-nocookie.com";
  /* seuls serveurs joignables, et seulement depuis le cadre du lecteur : la page du jeu n’a aucun droit de connexion (CSP) */
  static final Pattern YT = Pattern.compile("(^|.*\\.)(youtube-nocookie\\.com|youtube\\.com|ytimg\\.com|googlevideo\\.com|ggpht\\.com|gstatic\\.com|googleapis\\.com|google\\.com|doubleclick\\.net)$");
  static final Map<String, String> TYPES = new HashMap<String, String>();
  static {
    String[][] t = { { "html", "text/html" }, { "js", "text/javascript" }, { "css", "text/css" }, { "json", "application/json" }, { "webmanifest", "application/manifest+json" }, { "jpg", "image/jpeg" }, { "png", "image/png" }, { "webp", "image/webp" }, { "svg", "image/svg+xml" }, { "mp3", "audio/mpeg" }, { "txt", "text/plain" }, { "woff2", "font/woff2" } };
    for (String[] e : t) TYPES.put(e[0], e[1]);
  }
  WebView vue;
  Parole parole;
  long chute; /* dernière fermeture de la page par Android */

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    /* l’image passe aussi sous l’encoche ; les boutons, eux, s’en écartent (env(safe-area-inset-…)) */
    try { WindowManager.LayoutParams p = getWindow().getAttributes(); WindowManager.LayoutParams.class.getField("layoutInDisplayCutoutMode").setInt(p, 1); getWindow().setAttributes(p); } catch (Exception e) { /* avant Android 9 : pas d’encoche à gérer */ }
    parole = new Parole();
    montre();
  }

  void montre() {
    vue = new WebView(this);
    vue.setBackgroundColor(0xff120a22);
    vue.setOverScrollMode(View.OVER_SCROLL_NEVER);
    vue.setVerticalScrollBarEnabled(false);
    vue.setHorizontalScrollBarEnabled(false);
    vue.setHapticFeedbackEnabled(false);
    WebSettings r = vue.getSettings();
    r.setJavaScriptEnabled(true);
    r.setDomStorageEnabled(true);
    r.setMediaPlaybackRequiresUserGesture(false);
    r.setAllowFileAccess(false);
    r.setAllowContentAccess(false);
    r.setSupportZoom(false);
    r.setTextZoom(100);
    r.setUseWideViewPort(true);
    r.setLoadWithOverviewMode(false);
    vue.addJavascriptInterface(new Pont(), "babiPont");
    vue.setWebViewClient(new Client());
    setContentView(vue, new ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
    plein();
    vue.loadUrl(PAGE + getPreferences(MODE_PRIVATE).getInt("niveau", 1));
  }

  void message(String m) {
    TextView t = new TextView(this); t.setText(m); t.setTextColor(0xfff3eef8); t.setTextSize(20); t.setGravity(Gravity.CENTER); t.setBackgroundColor(0xff120a22); t.setPadding(80, 40, 80, 40);
    t.setOnClickListener(new View.OnClickListener() { @Override public void onClick(View v) { montre(); } }); setContentView(t); plein();
  }

  @SuppressWarnings("deprecation") void plein() {
    getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
  }

  @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) plein(); }
  @Override protected void onPause() { dit("window.G&&G.game&&G.game.recule&&G.game.recule()"); super.onPause(); if (vue != null) vue.onPause(); parole.tais(); }
  @Override protected void onResume() { super.onResume(); if (vue != null) vue.onResume(); plein(); }
  @Override protected void onDestroy() { parole.ferme(); if (vue != null) vue.destroy(); super.onDestroy(); }
  /* le bouton retour ouvre la pause, passe un dialogue ou referme un menu : la touche Échap du jeu */
  @Override public void onBackPressed() { dit("window.G&&G.TACTILE&&G.TACTILE.coup('Escape')"); }
  void dit(String js) { if (vue != null) vue.evaluateJavascript(js, null); }

  static String type(String f) { int p = f.lastIndexOf('.'); String t = p < 0 ? null : TYPES.get(f.substring(p + 1).toLowerCase(Locale.ROOT)); return t == null ? "application/octet-stream" : t; }
  static Map<String, String> entetes() { Map<String, String> h = new HashMap<String, String>(); h.put("Content-Security-Policy", CSP); h.put("Cache-Control", "no-store"); h.put("X-Content-Type-Options", "nosniff"); return h; }
  static WebResourceResponse vide(int code, String mot) { return new WebResourceResponse("text/plain", "utf-8", code, mot, entetes(), new ByteArrayInputStream(new byte[0])); }

  /* un fichier du jeu, lu dans l’application ; tout autre chemin est refusé */
  static WebResourceResponse fichier(AssetManager a, String chemin) {
    String f = chemin == null || chemin.equals("/") || chemin.isEmpty() ? "index.html" : chemin.substring(1);
    if (f.contains("..") || f.startsWith("/")) return vide(403, "Forbidden");
    try { InputStream s = a.open("jeu/" + f, AssetManager.ACCESS_STREAMING); String t = type(f); return new WebResourceResponse(t, t.startsWith("text/") || t.endsWith("json") || t.endsWith("xml") ? "utf-8" : null, 200, "OK", entetes(), s); }
    catch (IOException e) { return vide(404, "Not Found"); }
  }

  class Client extends WebViewClient {
    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest q) {
      String h = q.getUrl().getHost();
      if (HOTE.equals(h)) return fichier(getAssets(), q.getUrl().getPath());
      return !q.isForMainFrame() && "https".equals(q.getUrl().getScheme()) && h != null && YT.matcher(h).matches() ? null : vide(403, "Forbidden");
    }
    @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest q) { return q.isForMainFrame() && !HOTE.equals(q.getUrl().getHost()); }
    /* mémoire trop juste : Android a fermé la page. On la rouvre avec des images plus légères au lieu de fermer le jeu (la partie est sauvegardée) ; si cela recommence aussitôt, on le dit au joueur. */
    @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
      if (v != vue) return true;
      ((ViewGroup) v.getParent()).removeView(v); v.destroy(); vue = null;
      boolean leger = getPreferences(MODE_PRIVATE).getInt("niveau", 1) == 2; long t = SystemClock.elapsedRealtime();
      if (leger && chute > 0 && t - chute < 120000) { chute = 0; message("Ce téléphone n’a pas assez de mémoire libre pour Babi Libre.\n\nFerme les autres applications, puis touche l’écran pour réessayer."); return true; }
      chute = t; getPreferences(MODE_PRIVATE).edit().putInt("niveau", 2).apply(); montre(); return true;
    }
  }

  /* ce que la page peut demander au téléphone, et rien d’autre : quitter, et faire lire une phrase par la voix française d’Android */
  class Pont {
    @JavascriptInterface public void quitter() { runOnUiThread(new Runnable() { @Override public void run() { finishAndRemoveTask(); } }); }
    @JavascriptInterface public boolean voix() { return parole.prete; }
    @JavascriptInterface public void dire(String id, String texte, float hauteur, float vitesse, float volume) { parole.dire(id, texte, hauteur, vitesse, volume); }
    @JavascriptInterface public void tais() { parole.tais(); }
  }

  class Parole extends UtteranceProgressListener implements TextToSpeech.OnInitListener {
    final TextToSpeech t = new TextToSpeech(Accueil.this, this);
    volatile boolean prete;
    @Override public void onInit(int etat) { if (etat != TextToSpeech.SUCCESS) return; try { prete = t.setLanguage(Locale.FRANCE) >= TextToSpeech.LANG_AVAILABLE; t.setOnUtteranceProgressListener(this); } catch (RuntimeException e) { prete = false; } }
    void dire(String id, String texte, float h, float v, float vol) { if (!prete || texte == null) { fini(id); return; } Bundle b = new Bundle(); b.putFloat(TextToSpeech.Engine.KEY_PARAM_VOLUME, Math.max(0, Math.min(1, vol))); t.setPitch(h); t.setSpeechRate(v); if (t.speak(texte.length() > 600 ? texte.substring(0, 600) : texte, TextToSpeech.QUEUE_FLUSH, b, id) != TextToSpeech.SUCCESS) fini(id); }
    void fini(final String id) { if (id == null || !id.matches("[a-z0-9]{1,16}")) return; runOnUiThread(new Runnable() { @Override public void run() { dit("window.babiDit&&babiDit('" + id + "')"); } }); }
    void tais() { try { t.stop(); } catch (RuntimeException e) { /* moteur absent */ } }
    void ferme() { try { t.shutdown(); } catch (RuntimeException e) { /* moteur absent */ } }
    @Override public void onStart(String id) { }
    @Override public void onDone(String id) { fini(id); }
    @Override @SuppressWarnings("deprecation") public void onError(String id) { fini(id); }
    @Override public void onStop(String id, boolean coupe) { fini(id); }
  }
}
