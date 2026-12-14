from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

s = MAIN.read_text(encoding="utf-8")

old = '''            webViewClient = WebViewClient()
            webChromeClient = WebChromeClient()
'''
new = '''            webViewClient = object : WebViewClient() {
                override fun onPageFinished(view: WebView?, url: String?) {
                    super.onPageFinished(view, url)
                    view?.evaluateJavascript(
                        """(function(){
                            if(document.getElementById('hc-touch-indicator')) return;
                            var dot=document.createElement('div');
                            dot.id='hc-touch-indicator';
                            dot.style.cssText='position:fixed;left:0;top:0;width:28px;height:28px;border:3px solid #fff;border-radius:50%;background:rgba(255,165,0,.55);box-shadow:0 0 0 2px #173a5e;transform:translate(-50%,-50%);pointer-events:none;z-index:2147483647;display:none;';
                            document.documentElement.appendChild(dot);
                            function mark(e){
                                dot.style.left=e.clientX+'px';
                                dot.style.top=e.clientY+'px';
                                dot.style.display='block';
                                clearTimeout(window.__hcTouchTimer);
                                window.__hcTouchTimer=setTimeout(function(){dot.style.display='none';},650);
                            }
                            document.addEventListener('pointerdown',mark,true);
                            document.addEventListener('pointermove',function(e){if(e.buttons)mark(e);},true);
                            document.addEventListener('touchstart',function(e){if(e.touches.length){var t=e.touches[0];mark({clientX:t.clientX,clientY:t.clientY});}},true);
                            document.addEventListener('touchmove',function(e){if(e.touches.length){var t=e.touches[0];mark({clientX:t.clientX,clientY:t.clientY});}},true);
                        })();""".trimIndent(),
                        null
                    )
                }
            }
            webChromeClient = WebChromeClient()
'''
assert old in s, "WebViewClient anchor not found"
s = s.replace(old, new, 1)

old = '''        root.addView(previewView, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(300)
        ))
'''
new = '''        previewView.isVerticalScrollBarEnabled = true
        previewView.overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
        root.addView(previewView, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(480)
        ))
'''
assert old in s, "preview height anchor not found"
s = s.replace(old, new, 1)

MAIN.write_text(s, encoding="utf-8")

g = GRADLE.read_text(encoding="utf-8")
assert "versionName '0.9.4'" in g, "expected 0.9.4 version anchor not found"
g = g.replace("versionName '0.9.4'", "versionName '0.9.5'", 1)
GRADLE.write_text(g, encoding="utf-8")

print("Applied 0.9.5 touch indicator, taller scrollable WebView preview and version update")
