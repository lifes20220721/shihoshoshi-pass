"""Execute the production Android inset listener against a small view/insets adapter.

The CI AAB build also compiles it against AndroidX/Android 36. Device rendering is
checked separately; these tests exercise dispatch, child propagation and lifecycle.
"""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
STUBS = {
    'android/view/View.java': '''package android.view;
public class View {
 public int l=2,t=3,r=4,b=5,requests=0;
 public androidx.core.view.ViewCompat.Listener listener;
 public int getPaddingLeft(){return l;} public int getPaddingTop(){return t;}
 public int getPaddingRight(){return r;} public int getPaddingBottom(){return b;}
 public void setPadding(int a,int c,int d,int e){l=a;t=c;r=d;b=e;}
}''',
    'android/view/Window.java': '''package android.view;
public class Window {public boolean fits=true; public final View decor=new View();
public View getDecorView(){return decor;}}''',
    'androidx/core/graphics/Insets.java': '''package androidx.core.graphics;
public class Insets {
 public final int left,top,right,bottom;
 private Insets(int l,int t,int r,int b){left=l;top=t;right=r;bottom=b;}
 public static Insets of(int l,int t,int r,int b){return new Insets(l,t,r,b);}
 public static final Insets NONE=of(0,0,0,0);
}''',
    'androidx/core/view/WindowCompat.java': '''package androidx.core.view;
public class WindowCompat {public static void setDecorFitsSystemWindows(android.view.Window w,boolean v){w.fits=v;}}''',
    'androidx/core/view/ViewCompat.java': '''package androidx.core.view;
public class ViewCompat {
 public interface Listener {WindowInsetsCompat apply(android.view.View v,WindowInsetsCompat insets);}
 public static void setOnApplyWindowInsetsListener(android.view.View v,Listener l){v.listener=l;}
 public static void requestApplyInsets(android.view.View v){v.requests++;}
}''',
    'androidx/core/view/WindowInsetsCompat.java': '''package androidx.core.view;
import androidx.core.graphics.Insets;
public class WindowInsetsCompat {
 public static class Type {public static int systemBars(){return 1;} public static int displayCutout(){return 2;} public static int ime(){return 4;}}
 public final Insets[] values,ignoring; public boolean consumed=false;
 public WindowInsetsCompat(Insets a,Insets c,Insets k){values=new Insets[]{a,c,k};ignoring=values.clone();}
 private WindowInsetsCompat(Insets[] a,Insets[] b){values=a;ignoring=b;}
 public Insets getInsets(int mask){return read(values,mask);}
 public Insets getInsetsIgnoringVisibility(int mask){return read(ignoring,mask);}
 private static Insets read(Insets[] values,int mask){int l=0,t=0,r=0,b=0;for(int i=0;i<3;i++)if((mask&(1<<i))!=0){Insets v=values[i];l=Math.max(l,v.left);t=Math.max(t,v.top);r=Math.max(r,v.right);b=Math.max(b,v.bottom);}return Insets.of(l,t,r,b);}
 public static class Builder {
  private final Insets[] values,ignoring;
  public Builder(WindowInsetsCompat i){values=i.values.clone();ignoring=i.ignoring.clone();}
  public Builder setInsets(int mask,Insets v){for(int i=0;i<3;i++)if((mask&(1<<i))!=0)values[i]=v;return this;}
  public Builder setInsetsIgnoringVisibility(int mask,Insets v){for(int i=0;i<3;i++)if((mask&(1<<i))!=0)ignoring[i]=v;return this;}
  public WindowInsetsCompat build(){return new WindowInsetsCompat(values,ignoring);}
 }
}'''
}

class NativeWindowInsets(unittest.TestCase):
    def test_system_bars_cutout_keyboard_and_dispatch(self):
        with tempfile.TemporaryDirectory(prefix='pass-window-insets-') as folder:
            base = Path(folder)
            for name, content in STUBS.items():
                file = base / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(content)
            sources = [str(file) for file in base.rglob('*.java')]
            sources += [str(ROOT / 'android-templates/PassWindowInsets.java'),
                        str(ROOT / 'tests/jvm/PassWindowInsetsTest.java')]
            subprocess.run(['java', '-m', 'jdk.compiler/com.sun.tools.javac.Main', '-d', folder, *sources],
                           check=True, capture_output=True)
            result = subprocess.run(['java', '-ea', '-cp', folder, 'com.pass.shared.PassWindowInsetsTest'],
                                    check=True, capture_output=True, text=True)
            self.assertIn('10 native inset checks passed', result.stdout)
            print(result.stdout.strip())

if __name__ == '__main__':
    unittest.main()
