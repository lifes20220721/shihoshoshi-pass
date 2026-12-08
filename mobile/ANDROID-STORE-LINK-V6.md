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

## 配信結果（2026-12-08）

- CI run [47986828931](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/47986828931) 成功。source commit `5fcadbb9389fc067b77385b79d9faa3f3093a825`。
- 添付で受領したCI成果物ZIPは7,771,347バイト、SHA-256 `0014ba825e66c4fba25624a0a66c68cce51ae2adfca501447287ec99519b32bd`。8ファイル・SHA256SUMS・provenance・実AABマニフェストを照合した。
- 署名済みAABは7,232,037バイト、SHA-256 `875835ceb692299d9f361a7a1055184cfe1d76a10ff7679ef1cea71ed83f32df`。アップロード証明書SHA-256 `0b9702d3ea6853d3c867fee29272e10cccd52354cf2bdfbe85a37e1c9f23b5cd` は既存と一致。署名検証合格、署名によるアプリペイロード変更なし。
- 教材40ファイルはv4とバイト一致。CI Web資産45件がAABと一致。課金・審査用の公開設定は従来どおり、両フラグfalse。新ネイティブプラグイン・遷移ヘルパーはDEXに存在。
- Nodeテスト10ファイル、配信Pythonテスト82件、実Javaヘルパー6シナリオ、ビルド済み審査UIフロー、Android bundleReleaseが合格。
- [内部テスト配信run 47994530719](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/47994530719) 成功。配信直前の最大コードは5。新しいeditでのAPI読み戻しでinternal=6・completed、署名済みAABのハッシュ一致、alpha/beta/production不変を確認。
- GoogleがchangesNotSentForReviewパラメーターを明示的に拒否したため、internalだけのeditと他トラック不変を再確認して、非対応パラメーターを省略した。クローズドテストの作成・審査送信操作・製品版への書き込みは実行していない。
- 配信要求はこの記録と同じコミットでenabled=false／mode=checkへ戻す。PR #1は下書き、未マージ。XServer/DNS/SSLは変更していない。
- [固定した署名済みAAB](https://drive.google.com/file/d/1rBbPxhoTnv7ACuCCg3bUk95R_F0psm1f/view) は所有者と既存配信サービスアカウントのreaderだけに共有。詳細は `ANDROID-STORE-LINK-V6-RESULT.json`。
- 実機でのPlayページ表示は未確認。利用者はアンインストールせずGoogle Playから更新し、関連ボタンがPlayストアアプリで行政書士PASSを開くことを確認する。同じAABを後でAlphaに使う判断は利用者の実機確認後。
