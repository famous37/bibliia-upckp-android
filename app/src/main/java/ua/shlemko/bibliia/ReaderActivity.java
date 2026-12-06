package ua.shlemko.bibliia;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.Insets;
import android.graphics.Rect;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.View;
import android.view.ActionMode;
import android.view.Menu;
import android.view.MenuItem;
import android.view.WindowInsets;
import android.webkit.*;
import android.widget.FrameLayout;
import android.window.OnBackInvokedDispatcher;
import java.io.*;
import java.util.Collections;
import java.util.HashSet;
import java.nio.charset.StandardCharsets;
import android.util.AtomicFile;
import org.json.JSONArray;
import org.json.JSONObject;

public final class ReaderActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final int IMPORT_COMMENTARIES = 411;
    private static final int MAX_PACK_BYTES = 48 * 1024 * 1024;
    private volatile boolean importing;
    private FrameLayout root;
    private WebView reader;
    private boolean handlingBack;
    private boolean darkBars;
    private String barMode = "light";
    private long lastRendererLoss = -1;
    private volatile int safeTop, safeBottom;
    private boolean immersive;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        root = new FrameLayout(this);
        setContentView(root);
        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        applyBars(dark);
        if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);
        root.setOnApplyWindowInsetsListener((view, wi) -> {
            int top, bottom, left, right, keyboard;
            if (Build.VERSION.SDK_INT >= 30) {
                Insets safe = wi.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                top=safe.top; bottom=safe.bottom; left=safe.left; right=safe.right;
                // Gesture navigation can have a smaller visible bar than its reserved touch area.
                // Keep the stable navigation inset until immersive reading is explicitly enabled.
                if (!immersive) {
                    int stableNav=wi.getInsetsIgnoringVisibility(WindowInsets.Type.navigationBars()).bottom;
                    int mandatory=wi.getInsets(WindowInsets.Type.mandatorySystemGestures()).bottom;
                    int tappable=wi.getInsets(WindowInsets.Type.tappableElement()).bottom;
                    bottom=Math.max(bottom,Math.max(stableNav,Math.max(mandatory,tappable)));
                }
                keyboard=wi.isVisible(WindowInsets.Type.ime())?wi.getInsets(WindowInsets.Type.ime()).bottom:0;
            } else {
                top=wi.getSystemWindowInsetTop(); bottom=wi.getStableInsetBottom();
                left=wi.getSystemWindowInsetLeft(); right=wi.getSystemWindowInsetRight();
                keyboard=wi.getSystemWindowInsetBottom()>bottom ? wi.getSystemWindowInsetBottom() : 0;
                if (immersive) {
                    top=0; bottom=0;
                    if(Build.VERSION.SDK_INT>=28&&wi.getDisplayCutout()!=null){
                        top=wi.getDisplayCutout().getSafeInsetTop();
                        bottom=wi.getDisplayCutout().getSafeInsetBottom();
                    }
                }
            }
            float density=getResources().getDisplayMetrics().density;
            safeTop=Math.round(top/density); safeBottom=(int)Math.ceil((keyboard>bottom?0:bottom)/density);
            view.setPadding(left,0,right,keyboard>bottom?keyboard:0);
            publishInsets();
            return wi;
        });
        root.requestApplyInsets();
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::back);
        openReader();
    }
    @SuppressLint("SetJavaScriptEnabled")
    private void openReader() {
        if (reader != null || isFinishing() || isDestroyed()) return;
        reader = new CitationWebView(this);
        root.addView(reader, new FrameLayout.LayoutParams(-1, -1));
        applyBars(barMode);
        WebSettings settings = reader.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setTextZoom(Math.round(100 * getResources().getConfiguration().fontScale));
        if (Build.VERSION.SDK_INT >= 33) settings.setAlgorithmicDarkeningAllowed(false);
        reader.setWebViewClient(new LocalEdition());
        reader.addJavascriptInterface(new Actions(), "BibleAndroid");
        reader.loadUrl("https://" + HOST + "/reader/index.html");
    }
    // Keep a single native selection toolbar; the Copy action appends a
    // source in the reader before setting the Android clipboard.
    private final class CitationWebView extends WebView {
        CitationWebView(Context context) { super(context); }
        @Override public ActionMode startActionMode(ActionMode.Callback callback, int type) {
            return super.startActionMode(new ActionMode.Callback2() {
                @Override public boolean onCreateActionMode(ActionMode mode, Menu menu) {
                    return callback.onCreateActionMode(mode,menu);
                }
                @Override public boolean onPrepareActionMode(ActionMode mode, Menu menu) {
                    return callback.onPrepareActionMode(mode,menu);
                }
                @Override public boolean onActionItemClicked(ActionMode mode, MenuItem item) {
                    if(item.getItemId()!=android.R.id.copy) return callback.onActionItemClicked(mode,item);
                    evaluateJavascript("window.copySelectionWithSource ? window.copySelectionWithSource() : ''", result -> {
                        String value="";
                        try { value=new JSONArray("["+result+"]").optString(0,""); } catch(Exception ignored) { }
                        if(value.isEmpty() || "null".equals(value)) {
                            callback.onActionItemClicked(mode,item);
                            return;
                        }
                        ((ClipboardManager)getSystemService(Context.CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Bible",value));
                        mode.finish();
                        evaluateJavascript("window.getSelection()?.removeAllRanges()",null);
                    });
                    return true;
                }
                @Override public void onGetContentRect(ActionMode mode, View view, Rect outRect) {
                    if (callback instanceof ActionMode.Callback2) ((ActionMode.Callback2) callback).onGetContentRect(mode,view,outRect);
                    else super.onGetContentRect(mode,view,outRect);
                }
                @Override public void onDestroyActionMode(ActionMode mode) { callback.onDestroyActionMode(mode); }
            },type);
        }
    }
    @SuppressWarnings("deprecation")
    private void applyBars(boolean dark) { applyBars(dark ? "dark" : "light"); }
    @SuppressWarnings("deprecation")
    private void applyBars(String mode) {
        barMode = "amoled".equals(mode) ? "amoled" : "dark".equals(mode) ? "dark" : "light";
        boolean dark = !"light".equals(barMode);
        darkBars = dark;
        int color = Color.parseColor("amoled".equals(barMode) ? "#000000" : dark ? "#17201C" : "#FAF8F2");
        root.setBackgroundColor(color);
        if (reader != null) reader.setBackgroundColor(color);
        getWindow().setStatusBarColor(Color.TRANSPARENT);
        getWindow().setNavigationBarColor(Color.TRANSPARENT);
        if (Build.VERSION.SDK_INT >= 29) {
            getWindow().setNavigationBarContrastEnforced(false);
            getWindow().setStatusBarContrastEnforced(false);
        }
        View decor = getWindow().getDecorView();
        int flags = decor.getSystemUiVisibility();
        int mask = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
        if (Build.VERSION.SDK_INT >= 30) {
            android.view.WindowInsetsController controller=getWindow().getInsetsController();
            if(controller!=null) {
                int appearance=android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS | android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                controller.setSystemBarsAppearance(dark?0:appearance,appearance);
            }
        } else {
            flags |= View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION;
            decor.setSystemUiVisibility(dark ? flags & ~mask : flags | mask);
        }
    }
    private void publishInsets() {
        if (reader != null) reader.evaluateJavascript("window.readerInsets && window.readerInsets("+safeTop+","+safeBottom+")",null);
    }
    @SuppressWarnings("deprecation")
    private void setReaderImmersive(boolean enabled) {
        immersive=enabled;
        if (Build.VERSION.SDK_INT >= 30) {
            android.view.WindowInsetsController controller=getWindow().getInsetsController();
            if(controller!=null) {
                controller.setSystemBarsBehavior(android.view.WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                if(enabled) controller.hide(WindowInsets.Type.systemBars());
                else controller.show(WindowInsets.Type.systemBars());
            }
        } else {
            View decor=getWindow().getDecorView();
            int mask=View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY;
            int flags=decor.getSystemUiVisibility();
            decor.setSystemUiVisibility(enabled?flags|mask:flags&~mask);
        }
        root.requestApplyInsets();
    }
    private AtomicFile commentaryFile() {
        return new AtomicFile(new File(getFilesDir(), "chrysostom-pack.json"));
    }
    private void pickCommentaryFile() {
        if (importing) return;
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("application/json");
        intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"application/json", "text/plain", "application/octet-stream"});
        try { startActivityForResult(intent, IMPORT_COMMENTARIES); }
        catch (android.content.ActivityNotFoundException ex) {
            android.widget.Toast.makeText(this, "Не знайдено засобу вибору файлів.", android.widget.Toast.LENGTH_LONG).show();
        }
    }
    @Override @SuppressWarnings("deprecation")
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != IMPORT_COMMENTARIES || result != RESULT_OK || data == null || data.getData() == null || importing) return;
        importing = true;
        final Uri uri = data.getData();
        new Thread(() -> {
            boolean success = false;
            try (InputStream input = getContentResolver().openInputStream(uri);
                 ByteArrayOutputStream buffer = new ByteArrayOutputStream()) {
                if (input == null) throw new IOException("No input");
                byte[] block = new byte[32768];
                int n;
                while ((n = input.read(block)) != -1) {
                    if (buffer.size() + n > MAX_PACK_BYTES) throw new IOException("Pack exceeds size limit");
                    buffer.write(block, 0, n);
                }
                byte[] bytes = buffer.toByteArray();
                validateCommentaries(bytes);
                AtomicFile file = commentaryFile();
                FileOutputStream output = file.startWrite();
                try { output.write(bytes); file.finishWrite(output); }
                catch (IOException error) { file.failWrite(output); throw error; }
                success = true;
            } catch (Exception ignored) { /* Preserve previous pack after unsuccessful validation. */ }
            final boolean ok = success;
            runOnUiThread(() -> {
                importing = false;
                if (reader != null && !isDestroyed()) reader.evaluateJavascript("window.commentaryImportComplete && window.commentaryImportComplete(" + ok + ")", null);
            });
        }, "chrysostom-import").start();
    }
    private void validateCommentaries(byte[] bytes) throws Exception {
        JSONObject pack = new JSONObject(new String(bytes, StandardCharsets.UTF_8));
        if (pack.getInt("schema") != 1 || !"chrysostom".equals(pack.optString("authorId"))) throw new IOException("Unsupported pack");
        JSONArray entries = pack.getJSONArray("entries");
        if (entries.length() == 0 || entries.length() > 5000) throw new IOException("Invalid size");
        JSONArray catalog;
        try (InputStream input = getAssets().open("reader/data/catalog.json");
             ByteArrayOutputStream buffer = new ByteArrayOutputStream()) {
            byte[] block = new byte[4096]; int n;
            while ((n = input.read(block)) != -1) buffer.write(block, 0, n);
            catalog = new JSONArray(buffer.toString("UTF-8"));
        }
        java.util.HashMap<Integer, Integer> counts = new java.util.HashMap<>();
        for (int i = 0; i < catalog.length(); i++) {
            JSONObject book = catalog.getJSONObject(i);
            if (!"app".equals(book.optString("section"))) counts.put(book.getInt("id"), book.getInt("count"));
        }
        HashSet<String> ids = new HashSet<>();
        for (int i = 0; i < entries.length(); i++) {
            JSONObject entry = entries.getJSONObject(i);
            String id = entry.getString("id");
            if (id.trim().isEmpty() || !ids.add(id) || entry.getString("title").trim().isEmpty() ||
                    entry.getString("edition").trim().isEmpty() || entry.getString("license").trim().isEmpty()) throw new IOException("Invalid metadata");
            JSONArray paragraphs = entry.getJSONArray("paragraphs");
            if (paragraphs.length() == 0) throw new IOException("Empty work");
            for (int j = 0; j < paragraphs.length(); j++)
                if (!(paragraphs.get(j) instanceof String) || paragraphs.getString(j).trim().isEmpty()) throw new IOException("Empty paragraph");
            if (!entry.isNull("book")) {
                Integer count = counts.get(entry.getInt("book"));
                int from = entry.getInt("from"), to = entry.getInt("to");
                if (count == null || from < 1 || to < from || to > count) throw new IOException("Invalid chapter range");
                if (entry.has("verses")) {
                    JSONArray v = entry.getJSONArray("verses");
                    if (from != to || v.length() != 2 || v.getInt(0) < 1 || v.getInt(1) < v.getInt(0)) throw new IOException("Invalid verse range");
                }
                if (entry.has("chapters")) {
                    JSONArray chapters = entry.getJSONArray("chapters");
                    for (int j = 0; j < chapters.length(); j++) if (chapters.getInt(j) < from || chapters.getInt(j) > to) throw new IOException("Invalid chapter list");
                }
            }
        }
    }
    private final class LocalEdition extends WebViewClient {
        @Override public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
            if (reader != view) return true;
            reader = null;
            setReaderImmersive(false);
            handlingBack = false;
            root.removeView(view);
            view.destroy();
            if (isFinishing() || isDestroyed()) return true;

            long now = SystemClock.elapsedRealtime();
            boolean firstLoss = lastRendererLoss < 0 || now - lastRendererLoss > 300_000;
            lastRendererLoss = now;
            if (firstLoss) {
                root.post(ReaderActivity.this::openReader);
            } else {
                int theme = darkBars ? AlertDialog.THEME_DEVICE_DEFAULT_DARK : AlertDialog.THEME_DEVICE_DEFAULT_LIGHT;
                new AlertDialog.Builder(ReaderActivity.this, theme)
                        .setTitle(R.string.recovery_title)
                        .setMessage(R.string.recovery_message)
                        .setPositiveButton(R.string.recovery_retry, (dialog, which) -> openReader())
                        .setNegativeButton(R.string.recovery_exit, (dialog, which) -> finish())
                        .setOnCancelListener(dialog -> finish())
                        .show();
            }
            return true;
        }
        @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) { return true; }
        @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
            Uri url = request.getUrl();
            String path = url.getPath();
            if ("GET".equals(request.getMethod()) && "https".equals(url.getScheme()) && HOST.equals(url.getHost())
                    && path != null && path.startsWith("/reader/") && !path.contains("..")) {
                if ("/reader/data/imported-commentaries.json".equals(path)) {
                    try {
                        WebResourceResponse response = new WebResourceResponse("application/json", "utf-8", commentaryFile().openRead());
                        response.setResponseHeaders(Collections.singletonMap("Cache-Control", "no-store"));
                        return response;
                    } catch (IOException ignored) {
                        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", Collections.emptyMap(), new ByteArrayInputStream(new byte[0]));
                    }
                }
                String mime = path.endsWith(".html") ? "text/html" : path.endsWith(".js") ? "application/javascript" :
                    path.endsWith(".css") ? "text/css" : path.endsWith(".json") ? "application/json" :
                    path.endsWith(".png") ? "image/png" : null;
                if (mime != null) {
                    try {
                        return new WebResourceResponse(mime, path.endsWith(".png") ? null : "utf-8", getAssets().open(path.substring(1)));
                    } catch (IOException ignored) { /* Return a local 404 below. */ }
                }
            }
            return new WebResourceResponse("text/plain","utf-8",404,"Not Found",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
        }
    }
    public final class Actions {
        @JavascriptInterface public void openPrivacyPolicy(){runOnUiThread(()->{
            try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse("https://famous37.github.io/kalendar-upckp-android/privacy-bibliia.html")));}
            catch(android.content.ActivityNotFoundException ignored){}
        });}
        @JavascriptInterface public boolean playDistribution(){return BuildConfig.PLAY_DISTRIBUTION;}
        @JavascriptInterface public String appVersion(){return UpdateChecker.version(ReaderActivity.this);}
        @JavascriptInterface public String updateStatus(){return UpdateChecker.status(ReaderActivity.this);}
        @JavascriptInterface public boolean automaticUpdates(){return UpdateChecker.enabled(ReaderActivity.this);}
        @JavascriptInterface public void checkUpdates(){runOnUiThread(ReaderActivity.this::checkUpdatesManually);}
        @JavascriptInterface public void setAutomaticUpdates(boolean enabled){if(BuildConfig.PLAY_DISTRIBUTION)return;runOnUiThread(()->{
            UpdateChecker.setEnabled(ReaderActivity.this,enabled);
            if(enabled&&Build.VERSION.SDK_INT>=33&&checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS)!=android.content.pm.PackageManager.PERMISSION_GRANTED)
                requestPermissions(new String[]{android.Manifest.permission.POST_NOTIFICATIONS},412);
        });}
        @JavascriptInterface public void updateNotifications(){if(BuildConfig.PLAY_DISTRIBUTION)return;runOnUiThread(()->{
            if(Build.VERSION.SDK_INT>=33&&checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS)!=android.content.pm.PackageManager.PERMISSION_GRANTED)
                requestPermissions(new String[]{android.Manifest.permission.POST_NOTIFICATIONS},412);
            else {
                Intent intent=new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(android.provider.Settings.EXTRA_APP_PACKAGE,getPackageName());
                try{startActivity(intent);}catch(android.content.ActivityNotFoundException ignored){}
            }
        });}
        @JavascriptInterface public void importCommentaries() { runOnUiThread(ReaderActivity.this::pickCommentaryFile); }
        @JavascriptInterface public void openCommentarySource(String value) {
            if (value == null) return;
            Uri uri = Uri.parse(value);
            String host = uri.getHost();
            if (!"https".equals(uri.getScheme()) || uri.getUserInfo() != null ||
                    !("parafia.org.ua".equals(host) || "blagovist.info".equals(host) || "azbyka.ru".equals(host) || "azbyka.org".equals(host) || "ccat.sas.upenn.edu".equals(host) || "dev.bakeracademic.com".equals(host) || "www.biblegateway.com".equals(host) || "www.researchgate.net".equals(host) || "bible.usccb.org".equals(host) || "www.newadvent.org".equals(host) || "www.oca.org".equals(host) || "www.vatican.va".equals(host) || "opc.org".equals(host) || "www.crivoice.org".equals(host) || ("github.com".equals(host) && uri.getPath() != null && uri.getPath().startsWith("/PatristicTextArchive/pta_data/blob/")) || ("creativecommons.org".equals(host) && "/licenses/by/4.0/".equals(uri.getPath())))) return;
            runOnUiThread(() -> {
                try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); }
                catch (android.content.ActivityNotFoundException e) {
                    new AlertDialog.Builder(ReaderActivity.this).setMessage("Не знайдено браузера для відкриття джерела.")
                            .setPositiveButton(android.R.string.ok, null).show();
                }
            });
        }
        @JavascriptInterface public String safeInsets() { return "["+safeTop+","+safeBottom+"]"; }
        @JavascriptInterface public void immersive(boolean enabled) { runOnUiThread(() -> setReaderImmersive(enabled)); }
        @JavascriptInterface public boolean systemDark() {
            return (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        }
        @JavascriptInterface public void themeMode(String mode) { runOnUiThread(() -> applyBars(mode)); }
        @JavascriptInterface public void theme(boolean dark) { runOnUiThread(() -> applyBars(dark)); }
        @JavascriptInterface public void copy(String text) {
            runOnUiThread(() -> ((ClipboardManager)getSystemService(Context.CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Біблія",text)));
        }
        @JavascriptInterface public void share(String text) {
            runOnUiThread(() -> startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT,text),"Поділитися уривком")));
        }
    }
    // API 33+ enters through OnBackInvokedDispatcher. Older devices call onBackPressed.
    @Override @SuppressLint("GestureBackNavigation") @SuppressWarnings("deprecation")
    public void onBackPressed() { back(); }
    private void back() {
        WebView currentReader = reader;
        if (currentReader == null) {
            finish();
            return;
        }
        if (handlingBack) return;
        handlingBack = true;
        currentReader.evaluateJavascript("window.readerBack && window.readerBack()", result -> {
            if (reader != currentReader) return;
            handlingBack = false;
            if (!"true".equals(result) && !isFinishing()) finish();
        });
    }
    @Override public void onConfigurationChanged(Configuration configuration) {
        super.onConfigurationChanged(configuration);
        if (reader != null) {
            reader.getSettings().setTextZoom(Math.round(100 * configuration.fontScale));
            reader.evaluateJavascript("window.refreshSystemTheme && window.refreshSystemTheme()", null);
        }
    }
    @Override protected void onResume() {
        super.onResume();
        if(BuildConfig.PLAY_DISTRIBUTION){UpdateChecker.setEnabled(this,false);return;}
        UpdateChecker.schedule(this);
        if(UpdateChecker.enabled(this))new Thread(()->{
            UpdateChecker.Result result=UpdateChecker.check(getApplicationContext(),false);
            UpdateChecker.notifyUpdate(getApplicationContext(),result);
        },"bibliia-update-on-resume").start();
    }
    private void checkUpdatesManually(){
        if(BuildConfig.PLAY_DISTRIBUTION)return;
        android.widget.Toast.makeText(this,"Перевіряємо оновлення…",android.widget.Toast.LENGTH_SHORT).show();
        new Thread(()->{
            UpdateChecker.Result result=UpdateChecker.check(getApplicationContext(),true);
            runOnUiThread(()->{
                if(isFinishing()||isDestroyed())return;
                if(reader!=null)reader.evaluateJavascript("window.refreshUpdateStatus && window.refreshUpdateStatus()",null);
                int theme=darkBars?AlertDialog.THEME_DEVICE_DEFAULT_DARK:AlertDialog.THEME_DEVICE_DEFAULT_LIGHT;
                AlertDialog.Builder dialog=new AlertDialog.Builder(this,theme).setTitle("Оновлення Біблії");
                if(result.busy)dialog.setMessage("Перевірка вже виконується. Спробуйте ще раз.");
                else if(result.error)dialog.setMessage("Не вдалося перевірити оновлення. Перевірте підключення до інтернету.");
                else if(result.available()){
                    dialog.setMessage("Встановлено: "+result.current+"\\nДоступно: "+result.latest.replaceFirst("^v","")+"\\nЗавантажте APK з офіційного GitHub. Android перевірить підпис під час встановлення.")
                        .setPositiveButton("Відкрити оновлення",(d,w)->{
                            try{startActivity(UpdateChecker.releaseIntent(result.url));}
                            catch(android.content.ActivityNotFoundException e){android.widget.Toast.makeText(this,"Не знайдено браузера.",android.widget.Toast.LENGTH_LONG).show();}
                        }).setNegativeButton("Пізніше",null).show();return;
                }else dialog.setMessage("У вас актуальна версія: "+result.current);
                dialog.setPositiveButton("Гаразд",null).show();
            });
        },"bibliia-manual-update").start();
    }
    @Override protected void onPause() {
        if (reader != null) reader.evaluateJavascript("window.savePlace && window.savePlace()",null);
        super.onPause();
    }
    @Override protected void onDestroy() {
        if (reader != null) {
            root.removeView(reader);
            reader.removeJavascriptInterface("BibleAndroid");
            reader.destroy();
            reader = null;
        }
        super.onDestroy();
    }
}
