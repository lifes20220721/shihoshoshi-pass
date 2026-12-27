package com.pass.shared;

import android.view.View;
import android.view.Window;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;

/** Keep the entire WebView (including nested study pages) inside system bars. */
public final class PassWindowInsets {
    private PassWindowInsets() {}

    public static void install(Window window) {
        // Use one native owner on every supported Android version. Capacitor's
        // SystemBars.insetsHandling must be "disable" to avoid a second owner.
        WindowCompat.setDecorFitsSystemWindows(window, false);
        View decor = window.getDecorView();
        final int left = decor.getPaddingLeft();
        final int top = decor.getPaddingTop();
        final int right = decor.getPaddingRight();
        final int bottom = decor.getPaddingBottom();
        final int bars = WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout();
        final int ime = WindowInsetsCompat.Type.ime();
        ViewCompat.setOnApplyWindowInsetsListener(decor, (view, insets) -> {
            Insets safe = insets.getInsets(bars);
            Insets keyboard = insets.getInsets(ime);
            // Always derive from the original padding: rotation, keyboard and
            // repeated dispatch must not accumulate padding or leave stale gaps.
            view.setPadding(left + safe.left, top + safe.top, right + safe.right,
                bottom + Math.max(safe.bottom, keyboard.bottom));
            // Children already live inside these bounds. Zero handled insets so
            // Chromium/CSS env(safe-area-inset-*) cannot add them a second time.
            // Do not return CONSUMED: subsequent inset recalculation must work.
            return new WindowInsetsCompat.Builder(insets)
                .setInsets(bars | ime, Insets.NONE)
                .setInsetsIgnoringVisibility(bars, Insets.NONE)
                .build();
        });
        ViewCompat.requestApplyInsets(decor);
    }
}
