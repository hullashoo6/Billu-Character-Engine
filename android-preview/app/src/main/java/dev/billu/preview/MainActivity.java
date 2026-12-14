package dev.billu.preview;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import java.io.ByteArrayInputStream;
import java.util.Collections;
import java.util.Map;
import java.util.HashMap;
public final class MainActivity extends Activity {
  private WebView view;
  private static final String HOST="billu-local.invalid";
  private static final Map<String,String> ASSETS;
  static {
    Map<String,String> map=new HashMap<>();
    map.put("/rig-v2", "rig-v2.html");
    map.put("/rig-v2.css", "rig-v2.css");
    map.put("/rig-v2.mjs", "rig-v2.mjs");
    map.put("/billu-rigged.glb", "Billu-Rigged.glb");
    map.put("/three.module.js", "three.module.js");
    map.put("/three.core.js", "three.core.js");
    map.put("/addons/loaders/GLTFLoader.js", "GLTFLoader.js");
    map.put("/addons/utils/BufferGeometryUtils.js", "BufferGeometryUtils.js");
    map.put("/addons/utils/SkeletonUtils.js", "SkeletonUtils.js");
    ASSETS=Collections.unmodifiableMap(map);
  }
  private static WebResourceResponse missing(){
    return new WebResourceResponse("text/plain","UTF-8",404,"Not found",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
  }
  @Override public void onCreate(Bundle state){
    super.onCreate(state);
    view=new WebView(this);view.getSettings().setJavaScriptEnabled(true);
    view.getSettings().setAllowFileAccess(false);view.getSettings().setAllowContentAccess(false);
    view.getSettings().setJavaScriptCanOpenWindowsAutomatically(false);
    view.getSettings().setDomStorageEnabled(false);
    view.setWebViewClient(new WebViewClient(){
      @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest request){return true;}
      @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest request){
        if(!"https".equals(request.getUrl().getScheme())||!HOST.equals(request.getUrl().getHost())||!"GET".equals(request.getMethod()))return missing();
        String a=ASSETS.get(request.getUrl().getPath());if(a==null)return missing();
        String mime=a.endsWith(".glb")?"model/gltf-binary":a.endsWith(".html")?"text/html":a.endsWith(".css")?"text/css":"text/javascript";
        try{return new WebResourceResponse(mime,a.endsWith(".glb")?null:"UTF-8",getAssets().open(a));}catch(Exception ignored){return missing();}
      }
    });
    setContentView(view);view.loadUrl("https://"+HOST+"/rig-v2");
  }
  @Override public void onPause(){if(view!=null)view.onPause();super.onPause();}
  @Override public void onResume(){super.onResume();if(view!=null)view.onResume();}
  @Override public void onDestroy(){if(view!=null){view.stopLoading();view.destroy();view=null;}super.onDestroy();}
}
