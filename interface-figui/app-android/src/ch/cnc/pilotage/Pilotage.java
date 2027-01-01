package ch.cnc.pilotage;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.ContentValues;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkRequest;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.provider.MediaStore;
import android.provider.Settings;
import android.text.InputType;
import android.util.Base64;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.Toast;

import java.io.IOException;
import java.io.OutputStream;
import java.util.Collections;

/**
 * Affiche FigUI pour la CNC, sans les gestes du navigateur.
 *
 * La page est dans l'app : elle s'ouvre même pendant un mouvement, alors que FluidNC
 * refuse alors de servir ses fichiers. Elle garde l'adresse de la carte comme origine,
 * donc FigUI lui parle exactement comme s'il venait d'elle.
 */
public class Pilotage extends Activity {
    private static final String ADRESSE_USINE = "192.168.0.1";
    private static final int CHOIX_FICHIER = 1;

    /** Les téléchargements de FigUI sont des liens « blob: », que WebView ne sait pas enregistrer. */
    private static final String TELECHARGEMENTS =
        "(function(){if(window.__cncTel)return;window.__cncTel=1;"
        + "var clic=HTMLAnchorElement.prototype.click;"
        + "HTMLAnchorElement.prototype.click=function(){"
        + "if(!this.download||this.href.indexOf('blob:')!==0)return clic.call(this);"
        + "var nom=this.download;fetch(this.href).then(function(r){return r.blob()}).then(function(b){"
        + "var l=new FileReader();l.onload=function(){CNC.enregistrer(nom,String(l.result).split(',')[1]||'')};"
        + "l.readAsDataURL(b)})}})()";

    private final Handler principal = new Handler(Looper.getMainLooper());
    private SharedPreferences reglages;
    private FrameLayout cadre;
    private WebView page;
    private ConnectivityManager reseaux;
    private ConnectivityManager.NetworkCallback suiviWifi;
    private ValueCallback<Uri[]> fichierAttendu;
    private boolean oublierHistorique;

    @Override
    protected void onCreate(Bundle etat) {
        super.onCreate(etat);
        // Écran éteint = page endormie : on perdrait l'affichage en plein usinage
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        reglages = getSharedPreferences("reglages", MODE_PRIVATE);
        cadre = new FrameLayout(this);
        cadre.setBackgroundColor(Color.rgb(0x1e, 0x1e, 0x1e));
        setContentView(cadre);
        creerPage();
        suivreWifi();
        charger();
        if (!reglages.getBoolean("aide_vue", false)) {
            reglages.edit().putBoolean("aide_vue", true).apply();
            Toast.makeText(this, "Bouton ou geste Retour : menu de l'app", Toast.LENGTH_LONG).show();
        }
    }

    private void creerPage() {
        page = new WebView(this);
        page.setBackgroundColor(Color.rgb(0x1e, 0x1e, 0x1e));
        WebSettings s = page.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setSupportZoom(false);
        s.setTextZoom(100);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);

        // Le but de l'app : un appui long n'est qu'un appui. Ni menu, ni sélection, ni
        // vibration. Les champs de texte gardent le leur (copier, coller).
        page.setHapticFeedbackEnabled(false);
        page.setOnLongClickListener(new View.OnLongClickListener() {
            @Override
            public boolean onLongClick(View v) {
                return page.getHitTestResult().getType() != WebView.HitTestResult.EDIT_TEXT_TYPE;
            }
        });

        page.addJavascriptInterface(new Passerelle(), "CNC");
        page.setWebViewClient(new Client());
        page.setWebChromeClient(new Chrome());
        cadre.addView(page, new FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
    }

    private String adresse() {
        return reglages.getString("adresse", ADRESSE_USINE);
    }

    private void charger() {
        oublierHistorique = true;
        page.loadUrl("http://" + adresse() + "/");
    }

    // ------------------------------------------------------------ arrêt du mode continu

    /**
     * FigUI arrête un déplacement continu quand sa fenêtre perd le focus. WebView ne
     * l'annonce pas toujours, alors on le dit nous-mêmes. Et si même cela se perd, la
     * machine n'a jamais plus de 0,3 s de déplacement d'avance.
     */
    private void arreterDeplacement() {
        if (page != null) page.evaluateJavascript("window.dispatchEvent(new Event('blur'))", null);
    }

    @Override
    public void onWindowFocusChanged(boolean aLeFocus) {
        super.onWindowFocusChanged(aLeFocus);
        if (!aLeFocus) arreterDeplacement();
    }

    @Override
    protected void onPause() {
        arreterDeplacement();
        super.onPause();
    }

    // ------------------------------------------------------------ Wi-Fi de la machine

    /**
     * Le Wi-Fi de la carte n'a pas Internet : Android enverrait nos demandes par le réseau
     * mobile. On attache donc l'app au Wi-Fi.
     */
    private void suivreWifi() {
        reseaux = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
        NetworkRequest demande = new NetworkRequest.Builder()
            .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
            .removeCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
            .build();
        suiviWifi = new ConnectivityManager.NetworkCallback() {
            @Override
            public void onAvailable(Network wifi) {
                reseaux.bindProcessToNetwork(wifi);
                annoncerReseau();
            }

            @Override
            public void onLost(Network wifi) {
                if (wifi.equals(reseaux.getBoundNetworkForProcess())) reseaux.bindProcessToNetwork(null);
                principal.post(new Runnable() {
                    @Override
                    public void run() { arreterDeplacement(); }
                });
            }
        };
        try {
            reseaux.requestNetwork(demande, suiviWifi);
        } catch (RuntimeException e) {
            suiviWifi = null; // l'app marche encore si le Wi-Fi est le réseau par défaut
        }
    }

    /** FigUI se reconnecte tout de suite sur cet événement, au lieu d'attendre son prochain essai. */
    private void annoncerReseau() {
        principal.post(new Runnable() {
            @Override
            public void run() {
                if (page != null) page.evaluateJavascript("window.dispatchEvent(new Event('online'))", null);
            }
        });
    }

    // ------------------------------------------------------------ menu (touche Retour)

    @Override
    public void onBackPressed() {
        // L'éditeur de FigUI se ferme avec Retour
        if (page.canGoBack()) {
            page.goBack();
            return;
        }
        final String[] choix = {"Recharger la page", "Réglages Wi-Fi", "Adresse de la machine (" + adresse() + ")", "Quitter"};
        new AlertDialog.Builder(this)
            .setTitle("CNC")
            .setItems(choix, new DialogInterface.OnClickListener() {
                @Override
                public void onClick(DialogInterface d, int i) {
                    if (i == 0) charger();
                    else if (i == 1) ouvrir(new Intent(Settings.ACTION_WIFI_SETTINGS));
                    else if (i == 2) demanderAdresse();
                    else finish();
                }
            })
            .setNegativeButton("Fermer", null)
            .show();
    }

    private void demanderAdresse() {
        final EditText champ = new EditText(this);
        champ.setSingleLine(true);
        champ.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        champ.setText(adresse());
        champ.setSelectAllOnFocus(true);
        new AlertDialog.Builder(this)
            .setTitle("Adresse de la machine")
            .setMessage("Sur le Wi-Fi « FluidNC » : " + ADRESSE_USINE)
            .setView(champ)
            .setPositiveButton("Enregistrer", new DialogInterface.OnClickListener() {
                @Override
                public void onClick(DialogInterface d, int i) {
                    String a = champ.getText().toString().trim().replaceFirst("^https?://", "").replaceFirst("/.*$", "");
                    if (a.isEmpty()) a = ADRESSE_USINE;
                    if (!a.matches("[A-Za-z0-9.-]+(:[0-9]{1,5})?")) {
                        Toast.makeText(Pilotage.this, "Adresse non valable", Toast.LENGTH_LONG).show();
                        return;
                    }
                    reglages.edit().putString("adresse", a).apply();
                    charger();
                }
            })
            .setNegativeButton("Annuler", null)
            .show();
    }

    private void ouvrir(Intent i) {
        try {
            startActivity(i);
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, "Aucune app pour ouvrir ce lien", Toast.LENGTH_LONG).show();
        }
    }

    // ------------------------------------------------------------ page

    private boolean estLaCarte(Uri u) {
        return "http".equals(u.getScheme()) && adresse().equalsIgnoreCase(u.getAuthority());
    }

    private class Client extends WebViewClient {
        @Override
        public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if (!r.isForMainFrame() || !"GET".equals(r.getMethod()) || !estLaCarte(u)) return null;
            if (!"/".equals(u.getPath()) || u.getQuery() != null) return null;
            try {
                return new WebResourceResponse("text/html", "utf-8", 200, "OK",
                    Collections.singletonMap("Cache-Control", "no-store"), getAssets().open("index.html"));
            } catch (IOException e) {
                return null;
            }
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if (!r.isForMainFrame() || estLaCarte(u)) return false;
            String s = u.getScheme();
            if ("http".equals(s) || "https".equals(s)) ouvrir(new Intent(Intent.ACTION_VIEW, u));
            return true;
        }

        @Override
        public void onPageFinished(WebView v, String url) {
            if (oublierHistorique) v.clearHistory(); // sinon Retour rouvrirait l'ancienne adresse
            oublierHistorique = false;
            v.evaluateJavascript(TELECHARGEMENTS, null);
        }

        @Override
        public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            cadre.removeView(v);
            v.destroy();
            creerPage();
            charger();
            return true;
        }
    }

    /** Sans lui, pas de fenêtres de confirmation ni de choix de fichier. */
    private class Chrome extends WebChromeClient {
        @Override
        public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> retour, FileChooserParams p) {
            if (fichierAttendu != null) fichierAttendu.onReceiveValue(null);
            fichierAttendu = retour;
            // Tous les types : Android ne connaît pas .nc ni .gcode et les griserait
            Intent i = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
            i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE);
            try {
                startActivityForResult(i, CHOIX_FICHIER);
            } catch (ActivityNotFoundException e) {
                fichierAttendu = null;
                return false;
            }
            return true;
        }
    }

    @Override
    protected void onActivityResult(int demande, int resultat, Intent donnees) {
        super.onActivityResult(demande, resultat, donnees);
        if (demande != CHOIX_FICHIER || fichierAttendu == null) return;
        Uri[] choisis = null;
        if (resultat == RESULT_OK && donnees != null) {
            if (donnees.getClipData() != null) {
                choisis = new Uri[donnees.getClipData().getItemCount()];
                for (int i = 0; i < choisis.length; i++) choisis[i] = donnees.getClipData().getItemAt(i).getUri();
            } else if (donnees.getData() != null) {
                choisis = new Uri[] {donnees.getData()};
            }
        }
        fichierAttendu.onReceiveValue(choisis);
        fichierAttendu = null;
    }

    /** Seule porte ouverte à la page : écrire un fichier dans Téléchargements. */
    private class Passerelle {
        @JavascriptInterface
        public void enregistrer(String nom, String base64) {
            String message;
            if (Build.VERSION.SDK_INT < 29) {
                message = "Téléchargement possible à partir d'Android 10";
            } else {
                try {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.MediaColumns.DISPLAY_NAME, nom.replaceAll("[\\\\/:*?\"<>|]", "_"));
                    v.put(MediaStore.MediaColumns.MIME_TYPE, "application/octet-stream");
                    v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
                    Uri u = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                    if (u == null) throw new IOException("insert");
                    try (OutputStream o = getContentResolver().openOutputStream(u)) {
                        o.write(Base64.decode(base64, Base64.DEFAULT));
                    }
                    message = nom + " : enregistré dans Téléchargements";
                } catch (Exception e) {
                    message = "Fichier non enregistré (" + e.getMessage() + ")";
                }
            }
            final String texte = message;
            principal.post(new Runnable() {
                @Override
                public void run() { Toast.makeText(Pilotage.this, texte, Toast.LENGTH_LONG).show(); }
            });
        }
    }

    @Override
    protected void onDestroy() {
        if (suiviWifi != null) reseaux.unregisterNetworkCallback(suiviWifi);
        reseaux.bindProcessToNetwork(null);
        if (page != null) {
            cadre.removeView(page);
            page.destroy();
            page = null;
        }
        super.onDestroy();
    }
}
