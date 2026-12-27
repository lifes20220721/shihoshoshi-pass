package com.pass.shared;
import android.view.Window;
import android.view.View;
import androidx.core.graphics.Insets;
import androidx.core.view.WindowInsetsCompat;

public final class PassWindowInsetsTest {
    private static WindowInsetsCompat insets(int l,int t,int r,int b,int cutoutLeft,int keyboard) {
        return new WindowInsetsCompat(Insets.of(l,t,r,b),Insets.of(cutoutLeft,0,0,0),Insets.of(0,0,0,keyboard));
    }
    private static void padding(View v,int l,int t,int r,int b) {
        assert v.l==l && v.t==t && v.r==r && v.b==b : "Unexpected content bounds";
    }
    public static void main(String[] args) {
        Window window=new Window();
        PassWindowInsets.install(window);
        View view=window.decor;
        assert !window.fits && view.listener!=null && view.requests==1 : "Install must request an initial dispatch";
        WindowInsetsCompat portrait=insets(0,28,0,24,0,0);
        WindowInsetsCompat children=view.listener.apply(view,portrait);
        padding(view,2,31,4,29); // Gesture navigation: both top and bottom are outside WebView.
        assert portrait.getInsets(1).top==28 : "Do not mutate the source insets";
        assert children.getInsets(7).top==0 && children.getInsets(7).bottom==0;
        assert children.getInsetsIgnoringVisibility(3).top==0 && !children.consumed;
        view.listener.apply(view,portrait);padding(view,2,31,4,29); // No accumulation on redispatch.
        view.listener.apply(view,insets(0,28,0,48,0,0));padding(view,2,31,4,53); // Three-button navigation.
        view.listener.apply(view,insets(0,0,48,0,40,0));padding(view,42,3,52,5); // Landscape cutout and side nav.
        view.listener.apply(view,insets(0,28,0,24,0,320));padding(view,2,31,4,325); // IME is max, not sum.
        view.listener.apply(view,insets(0,28,0,48,0,20));padding(view,2,31,4,53); // Keep nav larger than IME.
        view.listener.apply(view,portrait);padding(view,2,31,4,29); // Keyboard dismissal restores bounds.
        view.listener.apply(view,insets(0,0,0,0,0,0));padding(view,2,3,4,5); // Hidden bars remove stale padding.
        Window recreated=new Window();PassWindowInsets.install(recreated);
        recreated.decor.listener.apply(recreated.decor,portrait);padding(recreated.decor,2,31,4,29);
        System.out.println("10 native inset checks passed");
    }
}
