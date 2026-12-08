# Android 1.2.0 / versionCode 6：関連アプリのストア遷移

2026-12-08の読み取り検査（run 47981284139 / job 147190985592）で内部テストはv5・completed、最大コード5と確認したため、新規ビルドは6とする。

## 変更

関連アプリのボタンだけがPassStoreLinksプラグインを呼ぶ。ネイティブ側で対象IDを既知の2アプリへ限定し、既存のreferrerを引き継いだHTTPSのPlay詳細URLを作る。
最初のACTION_VIEWには `com.android.vending` を明示する。ActivityNotFoundExceptionの場合だけ、同じHTTPS URLをパッケージ指定なしで開く。その他のエラーでは別の起動を繰り返さない。
教材・条文・判例等のリンクは従来のBrowser.open処理のまま。紹介特典と接続確認UIはfalse。
教材固定コミット・学習履歴のキー・課金設定・審査用公開鍵・アップロード署名鍵は変更しない。

## 検証

- Nodeの実アプリ画面テストで関連ボタンが専用プラグインへ正しいID・紹介元を渡すことを確認する。
- 同じ画面テストで教材の外部参照メッセージが従来のBrowser.openに渡り、ストアプラグインを呼ばないことを確認する。
- `python3 tests/jvm/test_store_links.py` が実際に組み込むStorePageLauncher.javaをコンパイルして実行する。Playパッケージ指定、ストアなしのHTTPSフォールバック、URL・紹介元の保持、別エラーでの二重起動防止、不正入力拒否を計6シナリオで検証する。
- Android CIのbundleReleaseでプラグイン本体・MainActivity登録をコンパイルし、AAB内のクラス・公開設定・両フラグ・教材・署名を検査する。
- JVMテストはインストール済みPlayアプリやテスターアカウントの表示を実測するものではない。Google Playからの更新後に利用者が実機で確認する。

## 配信と実機確認

署名済みAABは内部テストだけへ配信し、versionCode 6・completed・AABハッシュをAPIで読み戻す。Alpha、beta、productionは比較して不変を確認する。完了後に実行要求をdisabledへ戻す。
既存アプリはアンインストールせずPlayから更新する。versionNameは1.2.0のままなので、Play Consoleやアプリ情報の詳細にあるversionCode 6も確認する。
関連ボタンからPlayストアアプリの行政書士PASS詳細ページが開くことを実機で確認する。表示可否はそのPlayアカウントの参加資格・配信地域にも依存する。
同じAABを後からクローズドテストへ選択できるよう署名後のファイルを固定する。今回、クローズドテストの作成・審査送信・製品版配信・PRマージ・XServer/DNS/SSL変更は行わない。
