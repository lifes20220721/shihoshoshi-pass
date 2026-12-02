# Android通常設定 1.2.0：内部テストへの配信

対象は `com.shihoshoshipass.app`、versionCode 5、versionName 1.2.0。
2026-12-01の読み取り検査 run 46635220772 / job 142599933252 で、内部トラックは versionCode 4・completed、AAB一覧の最大コードは4だった。

`normal-release.json` を承認済みビルドの定義とする。紹介特典・接続確認UIはともにfalse。
教材固定コミット、保存キー、審査用公開鍵、旧認証サーバー、課金SDK・商品設定、関連アプリリンクは維持する。
課金SDKの診断送信を無効にする変更ではない。既存のデータセーフティ申告は維持する。

## ビルドと検証

1. 対象コミットを固定し、`npm ci` と `node scripts/fetch-sources.mjs` を実行する。
2. `npm test` と `python3 -m unittest discover -s automation -p 'test_*.py' -v` を実行する。
3. `node scripts/configure-normal-build.mjs`、`npm run build`、`node tests/reviewer-ui.cjs`、`node scripts/verify-normal-web.mjs` を実行する。
4. `npm run test:browser` で無料学習・履歴保持・設定・教材を確認する。
5. 新規の生成プロジェクトで `npm run native -- shihoshoshi android`、`node scripts/prepare-normal-android.mjs`、`bundleRelease` を実行する。
6. CIの固定コミット、manifest、アセット、公開設定、両フラグfalseを照合し、従来のアップロード鍵で署名・検証する。

CI `Build normal Android AAB` は未署名AABと照合用manifest・配布設定・SHA256SUMSを保存し、Playへは送信しない。
署名済みAABのハッシュと証明書を記録する。秘密鍵・パスワード・審査資格情報は成果物に含めない。

## 配信の境界

既存の `play-draft-upload.yml` と既存Workload Identityを使う。IAM・認証先・テスター設定は変更しない。
`play-internal-request.json` をcheckで読み取り確認してから、署名済みAABのDrive ID・サイズ・SHA-256・ソースコミットを固定しpublish-internalを実行する。
配信処理はinternalだけを更新する。Alpha・production等の全非internalトラックを編集前後・確定後に比較する。
実AABの接続確認UI・紹介フラグも検査する。登録済みコードが5以上なら、同一ハッシュの再実行を除き停止する。
配信後にinternalのversionCode・completedとAABのSHA-256をAPIで読み戻し、実行要求をdisabledへ戻す。
クローズドテストのリリース作成・審査送信・製品版配信は今回の処理に含めない。XServer・DNS・SSL・PRマージも行わない。

## 実機確認と後続工程

既存の内部テスターのGoogleアカウントでPlayの司法書士PASSを「更新」する。学習履歴を保持するためアンインストールしない。
Androidのアプリ情報で1.2.0を確認する。アプリ内教材のVer.2.0.0とは別の番号。
「学習通知・バックアップ」に接続確認（内部テスト）がないこと、紹介特典が無効なこと、無料学習・履歴保持・審査ログインと全教材表示を確認する。
今回の更新確認に新たな購入操作は不要。関連アプリのストア表示には行政書士PASS側の配信・参加条件も必要。
ユーザーの確認後、同じ署名済みAAB（同じSHA-256）をクローズドテストで選択できる。再ビルド・再署名はしない。

## 配信完了（2026-12-02）

[配信処理](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/46805895668)が成功。
Play APIで内部テストのversionCode 5・completedと、署名済みAABのSHA-256一致を読み戻した。
Alpha・beta・productionの全トラックが不変であることを比較確認した。実行要求はdisabledへ戻す。
署名証明書・教材40ファイル・課金と審査用の公開設定はv4と同一。接続確認UI・紹介特典はともにfalse。
GoogleがchangesNotSentForReviewを指定不可と返したため、internalだけの変更を再確認してそのパラメーターのみ省略して確定した。
[AAB・検証結果](ANDROID-NORMAL-V5-RESULT.json)を参照。実機での更新確認はユーザーがこれから実施する。
