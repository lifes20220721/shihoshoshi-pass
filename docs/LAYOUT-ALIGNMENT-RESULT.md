# 司法書士PASS：行政書士PASSに寄せたレイアウト調整の結果

Web本番配置とAndroid **versionCode 9 / versionName 1.2.3** の内部テスト配信・Play読み戻しを完了。
比較表を先に作成・コミットし、その方針に沿って司法書士側だけを変更した。

## 差分と揃えた内容

詳細な改修前の一覧は[比較表](LAYOUT-ALIGNMENT-COMPARISON.md)、実測値は[改修前](LAYOUT-BEFORE-METRICS.json)・[改修後](LAYOUT-AFTER-METRICS.json)を参照。

| 項目 | 改修前の主な差 | 今回の対応 |
| --- | --- | --- |
| ホーム構成 | 司法書士Webは全体が1枚のパネル | 案内・進捗・目的別リンク・ガイドを独立カードへ。上部の3記事と学習メニューへの入口を維持 |
| ヘッダー | 内側余白、書体、アプリのマーク配置が異なる | 紺グラデーション＋金の下線、明朝見出しと丸い「司」マーク、内側幅を共通化 |
| 幅・余白 | Webの多重余白、アプリ幅760px | 最大900px、左右18px/モバイル13px、カード20px/16px、間隔16pxへ |
| カード・ボタン | アプリは角丸18px/12px、別の緑と背景 | カード16px・ボタン10px。紺・緑・金・紙色・背景色を行政書士と同じ役割へ |
| メニュー | カード高や色面、アイコン配置が異なる | PC3列・モバイル2列、112〜128px、アイコン欄＋見出し。15メニューの内容・操作は維持 |
| 文字・行間 | アプリの見出し23px、ガイド行間1.95 | 見出し21px、主要見出し明朝、本文の行間約1.8に整理 |
| ガイド・フッター | 通常のリストリンクや左寄せ | 淡色リンクカード、中央揃えと折り返し。共通8リンク・関連記事・信頼情報を維持 |
| アプリ構成 | 行政書士はTWA、司法書士は専用ホーム＋同梱教材 | 構成・課金方式は維持し、専用ホームと同梱学習画面の見た目を調整 |

司法書士固有の11科目・15メニューと、AdSense第1段階の共通ナビを残すため、その構成差は意図的に維持している。行政書士の会員/課金機能・広告・教材・アイコンは移植していない。
アプリ比較はTWA設定・Web表示と司法書士のビルド表示によるもので、両Android実機を直接操作した比較ではない。

## 変更しなかったもの

- 教材・科目構成・問題データ・正答・解説。教材JavaScript32件は前版と同一。
- 全39操作ボタンのハンドラと読み上げ名（ホームの15メニューを含む）。
- アプリ操作JavaScriptは固定コミット情報の差を除き、前版とバイト一致。
- 審査用アクセスの設定画面内の位置・文言・ホームからの経路、認証処理、購入/復元、履歴キー。
- アプリ名・app-icons・パッケージID・署名、既存のネイティブWindowInsets対策。
- 記事・運営情報・プライバシー等17ページの本文とメタ情報。変更はCSS参照の更新だけ。
- robots.txt・sitemap.xml・canonical・転送設定、app-privacyとデータ削除、ads.txt。

## Web配置と公開確認

- 対象コミット：`adc0ad01598f553acecfc6d3da16ef54a84843cc`
- [成功CI 52929292142](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52929292142)、Artifact `18314003729`、95ファイル、sourceDirty=false。
- ZIP SHA-256：`c56b8f658acb225ab320467dc5dcfb61f868c74d51ef6bd1908fff8659d47d1d`
- [配置CI 52956670296](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52956670296)：成功。
- 接続：専用FTPS `shihoshi@xs968799.xsrv.jp`、応答230。配置先 `/home/xs968799/shihoshoshipass.com/public_html/`。
- 公開外バックアップ：`/home/xs968799/.pass-placement/20261231T113314Z-layout-adc0ad01598f-5ca17013/backup/shihoshoshipass.com/`
- 既存97件（95件＋ads.txt＋.htaccess）をバックアップし、読み戻し一致を確認。
- 公開21件だけを配置。styles.css・guides.css → 各HTML → index.html → service-worker.jsの順。
- FTPS **95/95一致**、公開HTTPS **95/95一致**。ads.txt・607バイトの.htaccessも不変。
- HTTP・www・index.htmlの既存正規化を維持。クエリ・パスも保持。
- サイトマップ18URLが200、固有title/descriptionと自己canonical、意図しないnoindex/nofollowなし。lastmod未記載を維持。
- 公開18ページ×360/1280pxの36通りで、表示・共通ナビ・はみ出しを確認。過去問・アイコン・アプリポリシー・認証healthz正常。
- 学習→記事→ホームの往復で学習履歴保持を確認。証明書検証は無効にしていない。

配置ファイル一覧：

1. `styles.css`
2. `guides.css`
3. `guides.html`
4. `about.html`
5. `how-to-use.html`
6. `install.html`
7. `exam.html`
8. `study-method.html`
9. `civil-law.html`
10. `real-estate-registration.html`
11. `company-commercial-registration.html`
12. `constitution.html`
13. `criminal-law.html`
14. `civil-procedure.html`
15. `execution-preservation.html`
16. `deposit-scrivener.html`
17. `privacy.html`
18. `contact.html`
19. `sources.html`
20. `index.html`
21. `service-worker.js`

主要URLの公開ハッシュ（全て200・一致。全95件は機械可読記録に保存）：

| ページ | URL | SHA-256 |
| --- | --- | --- |
| index.html | [https://shihoshoshipass.com/](https://shihoshoshipass.com/) | `1756031bc975822fbd9c50a1603f7adb920258cb9fd2c71e61b4899ab2f68226` |
| styles.css | [https://shihoshoshipass.com/styles.css](https://shihoshoshipass.com/styles.css) | `dc9f27699f3be6e8c4af581044096e66f4014fdab218c47cb02efaf9d1ed990b` |
| guides.css | [https://shihoshoshipass.com/guides.css](https://shihoshoshipass.com/guides.css) | `90c0fce4236d0729e73c51aa56a74b31e20fd3493829d441cc3f9a42f0294096` |
| guides.html | [https://shihoshoshipass.com/guides.html](https://shihoshoshipass.com/guides.html) | `1de9fe188b56578e8b28953d0d4c6ce094606011e1d99b50be9a51085d5e1d32` |
| privacy.html | [https://shihoshoshipass.com/privacy.html](https://shihoshoshipass.com/privacy.html) | `57e4d3853c8f65fddd5ceb904111f503828fb9d1c0a1cc8ac8093e12bc45626a` |
| contact.html | [https://shihoshoshipass.com/contact.html](https://shihoshoshipass.com/contact.html) | `2956e3f3c6955374ea4f2d7000a226a4f445361dea557eccab1db6b956de7f33` |
| sources.html | [https://shihoshoshipass.com/sources.html](https://shihoshoshipass.com/sources.html) | `78ed0786a28ed8bac0829eb6437474e9a47928cdc59a138a8f02cca318ad01fe` |
| robots.txt | [https://shihoshoshipass.com/robots.txt](https://shihoshoshipass.com/robots.txt) | `0e898aa591b01384973479696b71027babc98626bf2c89bc67df29138a4f1448` |
| sitemap.xml | [https://shihoshoshipass.com/sitemap.xml](https://shihoshoshipass.com/sitemap.xml) | `17a29b3c5d687b8ed8db2a3df245eba06eec54670b0be011b5d5dcd5602a3122` |

## アプリ配信・読み戻し

- パッケージ：`com.shihoshoshipass.app`、**versionCode 9 / versionName 1.2.3**。
- ソース：`5fe83d4406b91e39adc2068c0f3920d6601ceebb`。同梱Webの固定コミットは上記の`adc0ad0...`。
- [AAB CI 52930656984](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52930656984)：成功。
- 元の署名証明書と一致。署名検証、署名前後の全ペイロード一致、実manifestのpackage/versionを確認。
- 署名済みAAB：7,242,584バイト、SHA-256 `2bbabcfb56e60677077c0bd4545debb77a7aae52ac65fc3ba5e79ef04841e73a`。
- [内部テスト配信CI 52959162331](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52959162331)：成功。
- 新しいeditでPlayを読み戻し、internal=[9]、completed、AABハッシュ一致を確認。
- Alpha・Beta・製品版は、配信前/edit内/配信後の比較で無変更。
- 同梱教材41ファイル、学習JS32件と操作処理を維持。アプリの表示確認46ファイルは署名済みAABの内容とも一致。

## テストと残る確認

- 既存Web単体・再開・ガイド・技術確認と追加のレイアウト不変条件：全件合格。
- 配置Python25件、モバイル単体10件、配信処理83件、既存PHP結合11件：合格。
- ネイティブJVM2件（Insets10ケース・ストア遷移6ケース）：合格。
- ローカル/アプリCIは360・390・768・1280pxのWeb/アプリ8通りを確認。Web全18ページのモバイル/PC検査も合格。
- 実ビルドの審査経路、Username/Password画面、認証ハンドラの成功/失敗、ログアウト、権限失効、学習履歴保持を確認。
- 配置・内部配信の要求は完了後に無効化。

次はユーザーのAndroid実機で、アンインストールせず9/1.2.3へ更新して表示を確認する段階。Alpha配信はその後の別途指示待ち。
PR #1は下書き・未マージ。AdSense再審査・広告コード・DNS/SSL・Play申告の変更は行っていない。

## ソース変更ファイル一覧

以下49件はソース・CI・検証・文書を含む。本番へ配置したのは上記21件だけ。

- `.github/workflows/android-normal-aab.yml`
- `.github/workflows/layout-placement.yml`
- `about.html`
- `civil-law.html`
- `civil-procedure.html`
- `company-commercial-registration.html`
- `constitution.html`
- `contact.html`
- `criminal-law.html`
- `deposit-scrivener.html`
- `docs/LAYOUT-AFTER-METRICS.json`
- `docs/LAYOUT-ALIGNMENT-COMPARISON.md`
- `docs/LAYOUT-ALIGNMENT-RESULT.json`
- `docs/LAYOUT-ALIGNMENT-RESULT.md`
- `docs/LAYOUT-BEFORE-METRICS.json`
- `docs/LAYOUT-REFERENCE-SNAPSHOT.json`
- `exam.html`
- `execution-preservation.html`
- `guides.css`
- `guides.html`
- `how-to-use.html`
- `index.html`
- `install.html`
- `mobile/apps.json`
- `mobile/automation/play-internal-request.json`
- `mobile/automation/play_internal_release.py`
- `mobile/automation/test_play_internal_release.py`
- `mobile/normal-release.json`
- `mobile/scripts/build.mjs`
- `mobile/scripts/configure-normal-build.mjs`
- `mobile/scripts/prepare-normal-android.mjs`
- `mobile/scripts/verify-normal-web.mjs`
- `mobile/src/app.css`
- `mobile/src/index.html`
- `package.json`
- `privacy.html`
- `real-estate-registration.html`
- `scripts/layout-baseline.json`
- `scripts/layout-content-contract.json`
- `scripts/layout-placement-request.json`
- `scripts/place-layout.py`
- `service-worker.js`
- `sources.html`
- `study-method.html`
- `styles.css`
- `tests/layout-browser.cjs`
- `tests/layout-contract.cjs`
- `tests/layout-live.cjs`
- `tests/test_layout_placement.py`

全ハッシュ・Play読み戻し・実測値は[LAYOUT-ALIGNMENT-RESULT.json](LAYOUT-ALIGNMENT-RESULT.json)に保存。
