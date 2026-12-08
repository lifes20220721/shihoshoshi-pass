package com.pass.shared;

import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "PassStoreLinks")
public class StoreLinksPlugin extends Plugin {
    @PluginMethod
    public void open(PluginCall call) {
        if (getActivity() == null) { call.reject("Activity unavailable"); return; }
        getActivity().runOnUiThread(() -> {
            try {
                String mode = StorePageLauncher.open(call.getString("packageId"), call.getString("referrer", ""), (url, targetPackage) -> {
                    Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                    if (targetPackage != null) intent.setPackage(targetPackage);
                    try { getActivity().startActivity(intent); }
                    catch (ActivityNotFoundException missing) { throw new StorePageLauncher.NoHandler(missing); }
                });
                JSObject result = new JSObject();
                result.put("openedWith", mode);
                call.resolve(result);
            } catch (RuntimeException error) {
                call.reject("関連アプリのページを開けませんでした。");
            }
        });
    }
}
