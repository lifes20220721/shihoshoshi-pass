package com.pass.shared;

import java.net.URI;
import java.net.URLDecoder;
import java.util.ArrayList;
import java.util.List;

public class StorePageLauncherTest {
    private static final String APP = "com.gyoseishoshipass.app";
    private static final String REF = "utm_source=shihoshoshi_pass&utm_medium=app";
    public static void main(String[] args) throws Exception {
        List<String[]> calls = new ArrayList<>();
        String result = StorePageLauncher.open(APP, REF, (url, pkg) -> calls.add(new String[]{url,pkg}));
        assert result.equals("play-store") && calls.size()==1;
        assert calls.get(0)[1].equals("com.android.vending");
        URI uri = URI.create(calls.get(0)[0]);
        assert uri.getScheme().equals("https") && uri.getHost().equals("play.google.com");
        assert uri.getPath().equals("/store/apps/details");
        assert uri.getRawQuery().startsWith("id="+APP+"&referrer=");
        assert URLDecoder.decode(uri.getRawQuery().split("&referrer=",2)[1],"UTF-8").equals(REF);

        calls.clear();
        result = StorePageLauncher.open(APP, REF, (url,pkg) -> {
            calls.add(new String[]{url,pkg});
            if (pkg!=null) throw new StorePageLauncher.NoHandler(null);
        });
        assert result.equals("https") && calls.size()==2;
        assert calls.get(0)[1].equals("com.android.vending") && calls.get(1)[1]==null;
        assert calls.get(0)[0].equals(calls.get(1)[0]);

        calls.clear();
        try {
            StorePageLauncher.open(APP, REF, (url,pkg)->{calls.add(new String[]{url,pkg});throw new SecurityException("blocked");});
            throw new AssertionError("Security failure must be surfaced");
        } catch(SecurityException expected) { assert calls.size()==1; }

        calls.clear();
        try {
            StorePageLauncher.open(APP, REF, (url,pkg)->{calls.add(new String[]{url,pkg});throw new StorePageLauncher.NoHandler(null);});
            throw new AssertionError("No handler must be surfaced");
        } catch(StorePageLauncher.NoHandler expected) { assert calls.size()==2; }

        try { StorePageLauncher.open("unknown.app", REF, (u,p)->{throw new AssertionError("Unexpected launch");});throw new AssertionError(); }
        catch(IllegalArgumentException expected) {}
        try { StorePageLauncher.open(APP, new String(new char[2049]), (u,p)->{throw new AssertionError("Unexpected launch");});throw new AssertionError(); }
        catch(IllegalArgumentException expected) {}
        System.out.println("6 native store dispatch checks passed");
    }
}
