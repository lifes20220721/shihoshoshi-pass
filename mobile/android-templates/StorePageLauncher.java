package com.pass.shared;

import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;

/** Store-first dispatch policy, independent of Android so both branches run in JVM tests. */
public final class StorePageLauncher {
    private StorePageLauncher() {}
    public interface Starter { void start(String url, String targetPackage); }
    public static final class NoHandler extends RuntimeException {
        public NoHandler(Throwable cause) { super(cause); }
    }
    public static String open(String packageId, String referrer, Starter starter) {
        if (!"com.gyoseishoshipass.app".equals(packageId) && !"com.shihoshoshipass.app".equals(packageId)) {
            throw new IllegalArgumentException("Unsupported related app");
        }
        if (referrer == null || referrer.length() > 2048) throw new IllegalArgumentException("Invalid referrer");
        String url = "https://play.google.com/store/apps/details?id=" + packageId;
        if (!referrer.isEmpty()) {
            try { url += "&referrer=" + URLEncoder.encode(referrer, "UTF-8"); }
            catch (UnsupportedEncodingException impossible) { throw new IllegalStateException(impossible); }
        }
        try {
            starter.start(url, "com.android.vending");
            return "play-store";
        } catch (NoHandler unavailable) {
            starter.start(url, null);
            return "https";
        }
    }
}
