# 司法書士PASS：第1段階の実施結果

公開Webの配置、公開URLの技術検証、Android 1.2.2（versionCode 8）の内部テスト配信とPlay API読み戻しを完了。
作業は下書きPR #1のブランチのみ。Alpha・製品版配信、PRマージ、AdSense再審査、広告コード追加、DNS・SSL変更は行っていない。

## 技術確認一覧

| 項目 | 配置前の状態 | 対応・最終結果 |
| --- | --- | --- |
| robots.txt | 存在。AllowとSitemap指定あり | 内容を維持。公開HTML/CSS/JSを妨げないことを確認 |
| sitemap.xml | 18URL、lastmodなし | 全18URLが200。lastmodを新設せず、未確認の日付を追加していない |
| title・description | 各ページに存在 | 対象18ページで固有性を確認。トップのバージョン入りtitleを整理、信頼情報の説明を更新 |
| canonical | トップ・contact・sources・privacyに欠落 | 4ページへ追加。対象18ページが各ページの正規URLを指す |
| noindex/nofollow・X-Robots-Tag | 意図しない制限なし | 配置後も対象18ページに意図しない制限なし |
| HTTP/www/index.html | 同内容を200で返す重複URLあり | .htaccessに限定した転送規則を追加。301でHTTPS本体へ正規化、パスとクエリを保持 |
| 内部リンク・アンカー | 導線が分散 | ソース536件・公開ページ間431件を確認。共通ナビは18ページ、関連記事3件と理由は14ページ |
| モバイル/PC | 既存画面を維持する必要あり | 公開18ページ×360/1280pxの36通り、横はみ出しなし。ローカルは390pxも確認 |
| 学習機能 | 既存の解答・保存・再開を維持 | 教材・過去問表示、学習履歴を残した記事往復、再開、オフラインの既存テスト合格 |
| 信頼情報 | 制作目的・資格・編集方針が不足 | 本人の回答に基づき、非資格保有者・受験学習者であること、目的、一次資料確認・限界、訂正・広告との独立性を明記 |
| Webプライバシー | 配信元がGitHub Pagesのまま、広告方針未整備 | XServer配信へ訂正。第三者Cookie、Google広告Cookie、広告設定、学習記録、問い合わせ利用目的を追記 |
| 開発/未完成に見える表示 | トップにバージョン、紹介ページにもテスト配信説明 | バージョンは折りたたみへ。Android配信条件はinstallへ集約。空記事・準備中リンクの追加なし |
| app-privacy・ads.txt | 更新対象外 | 全て従来のバイト列を維持。データ削除セクションも変更なし |

アプリ用ポリシーの2HTMLは、変更禁止の指示に従いHTMLメタ情報の改訂対象から除外した。サイトマップの対象はWeb本体18ページ。
既存8科目別記事の本文セクションは変更前と同一。ナビゲーションと末尾の関連記事理由だけを変更した。

## 本番Web配置と照合

- Web固定コミット：`84adc6c9311e789b3867bfeebd8b31fc07aaa204`
- 成功CI：[52320968973](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52320968973)
- `shihoshoshi-xserver-static` Artifact ID：`18061605722`（95件、sourceDirty=false）
- Artifact ZIP SHA-256：`226188f5ee0eb1ff2e968dd98d82c354588ce462462da5f5f24dc0b4150c68ef`
- 配置run：[52321927755](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52321927755)
- 専用FTPS：`shihoshi@xs968799.xsrv.jp`、ログイン応答230。配置先：`/home/xs968799/shihoshoshipass.com/public_html/`
- 公開外バックアップ：`/home/xs968799/.pass-placement/20261228T150900Z-phase1-84adc6c9311e-d2e09364/backup/shihoshoshipass.com/`
- 既存バックアップ97件（管理対象95＋ads.txt＋既存.htaccess）、全件読み戻し済み。既存.htaccessの102バイトは保持。
- 配置21件（Web20＋.htaccess1）。service-worker.jsを最後に反映。95/95件のFTPS・HTTPSハッシュ一致、ads.txt不変。
- .htaccessはHTTP非公開のためFTPハッシュと301転送で検証。配置後SHA-256：`09e94aec95c0b78750dfb520f4af7c8337de85e4c6f5998dff57a09e734a0324`

配置ファイル（順序どおり）：

1. `guides.css`
2. `guides.html`
3. `about.html`
4. `how-to-use.html`
5. `install.html`
6. `exam.html`
7. `study-method.html`
8. `civil-law.html`
9. `real-estate-registration.html`
10. `company-commercial-registration.html`
11. `constitution.html`
12. `criminal-law.html`
13. `civil-procedure.html`
14. `execution-preservation.html`
15. `deposit-scrivener.html`
16. `privacy.html`
17. `contact.html`
18. `sources.html`
19. `index.html`
20. `.htaccess`
21. `service-worker.js`

主要公開URLの照合（全て最終応答200、SHA-256一致）：

| ページ | 公開URL | SHA-256 |
| --- | --- | --- |
| index.html | [https://shihoshoshipass.com/](https://shihoshoshipass.com/) | `bd86b649d0bddae19fb630aaacf5319a95d58d67d898a5d148595f09d89e3b62` |
| guides.html | [https://shihoshoshipass.com/guides.html](https://shihoshoshipass.com/guides.html) | `2f4807f400347e753756a9f6745be11a58dc692286687d317b2cd61f34e47626` |
| privacy.html | [https://shihoshoshipass.com/privacy.html](https://shihoshoshipass.com/privacy.html) | `6d377c451d300770ecb1f05fca28c48fcb2106fab8f60adc6cbd6a1e748f49f9` |
| contact.html | [https://shihoshoshipass.com/contact.html](https://shihoshoshipass.com/contact.html) | `c0ae339c90bfbe701296a8b83e1ff6a1a048aa898a267930466984429c86ecdd` |
| sources.html | [https://shihoshoshipass.com/sources.html](https://shihoshoshipass.com/sources.html) | `fbd141fe53e5208a7e7bae0da272c375364df15d7c99a9557cddf9d323af450a` |
| robots.txt | [https://shihoshoshipass.com/robots.txt](https://shihoshoshipass.com/robots.txt) | `0e898aa591b01384973479696b71027babc98626bf2c89bc67df29138a4f1448` |
| sitemap.xml | [https://shihoshoshipass.com/sitemap.xml](https://shihoshoshipass.com/sitemap.xml) | `17a29b3c5d687b8ed8db2a3df245eba06eec54670b0be011b5d5dcd5602a3122` |

HTTP本体・HTTP www・HTTPS wwwは301で`https://shihoshoshipass.com/`へ転送。`index.html?source=phase1`も301で`/?source=phase1`へ転送。
記事のパスとクエリも維持。`pass-review/healthz`は200かつok:true。
公開URLの[実ブラウザ検証52337331465](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52337331465)も成功。証明書検証を無効にしていない。
ローカルChromiumでは中継CAの信頼問題があったため、公開サイトの表示確認はCIで実施した。

## Web／アプリの切り分けと反映

| 領域 | 反映内容 | 配信方法 |
| --- | --- | --- |
| 公開Web | 上部の主題・まず読む記事・目的/科目入口、共通ナビ、関連記事理由、運営/編集/広告方針、Webプライバシー、URL正規化 | XServerへ今回配置済み |
| アプリから開くWebページ | 最新の学習ガイド、運営・出典・Webプライバシー | 公開Web更新がリンク先へ自動反映 |
| 端末内の同梱教材 | 学習ホームとcontact/sources/Web方針、共通ナビ、app-icons参照を更新。教材JS32件は前版と同一 | 固定コミットを上記Webコミットへ更新し、新AABへ同梱 |
| アプリ内の案内 | 学習ガイド・試験概要・勉強法・科目別・運営・出典の6入口、Webとアプリのポリシーの区別、アプリポリシーとデータ削除へのリンク | 新AABの内部テスト配信 |
| 維持するもの | 審査用アクセスの位置・文言・遷移、購入/復元、履歴キー、システムバー対策、紹介特典と接続UIの無効状態 | ソース・テスト・AABで維持を確認 |

- アプリ：`com.shihoshoshipass.app`、**versionCode 8 / versionName 1.2.2**
- アプリソース：`c6a952497ed4b1d82bac61087df54824e537361e`
- [AABビルド52321636740](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52321636740)：成功。
- 従来のアップロード署名証明書と一致。署名検証成功、署名前後のペイロード一致。
- 署名済みAAB：7,239,873バイト、SHA-256 `c0a5d7070459fb57aec4a5d3fa9511cbd102050a7e08af423c11fc861649ef8f`
- [内部テスト配信52336937446](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52336937446)：成功。新しいeditで読み戻し、internal=[8]・completed、AABハッシュ一致。
- Alpha・Beta・製品版は、配信前・edit内・配信後の比較で無変更。
- 次はユーザーのAndroid実機で更新して案内/リンク/プライバシーを確認。Alphaへの配信は別途の指示後。

第2・3段階でも、外部ページだけか同梱/アプリ内表示も変えるかを毎回分類する。同梱に変更があれば固定コミット更新・新ビルド・内部テストを実施し、Alphaは実機確認と別途承認後に進める。

## テスト・保持確認

- Webの既存教材/履歴/再開/ガイド検証＋追加品質検証：合格。リンク/アンカー536件。
- 配置Python 19件、モバイル単体10件、配信処理83件：全件合格。
- ネイティブJVM 2件（Insets10ケース、ストア遷移6ケース）：合格。
- 既存PHPインストーラー結合11件：CIで全件合格（[52322767752](https://github.com/lifes20220721/shihoshoshi-pass/actions/runs/52322767752)）。
- 実ビルド＋認証ハンドラー：案内6リンク、ポリシー、審査ログイン失敗/成功、全機能表示、ログアウト、権限失効、履歴保持を確認。
- モバイル2アプリの既存ブラウザ検証、Web18ページのモバイル/PC検証：合格。
- 本番実ブラウザ36通り、教材・過去問・app-icons・アプリポリシー・ads.txt・healthz、記事往復後の履歴保持：合格。
- 配置/配信/臨時ライブ検証の要求は完了後に全て無効化。

HTTP/wwwからHTTPS本体への正規化ではoriginが異なるため、HTTP/wwwで作ったlocalStorageを自動移行する機能はない。既存HTTPS本体の学習履歴を削除・変更せず、履歴保持を検証した。

## 改訂時に参照した一次情報

- [Google AdSense「必須コンテンツ」](https://support.google.com/adsense/answer/1348695?hl=ja)（取得200、Cookie・パーソナライズ広告の記載を確認）
- [Google「広告」](https://policies.google.com/technologies/ads?hl=ja)（取得200）
- 運営者の資格・立場・目的は、このタスクでの本人回答に基づく。
- 既存試験記事の数値や出典確認日は改訂していない。

## 変更ファイルの全一覧

本番配置した21件と、GitHubで管理する以下50件は別の一覧。アプリ・テスト・文書・CIを公開フォルダへ転送していない。

- `.github/workflows/android-normal-aab.yml`
- `.github/workflows/phase1-live-browser.yml`
- `.github/workflows/phase1-placement.yml`
- `.github/workflows/verify.yml`
- `about.html`
- `civil-law.html`
- `civil-procedure.html`
- `company-commercial-registration.html`
- `constitution.html`
- `contact.html`
- `criminal-law.html`
- `deposit-scrivener.html`
- `docs/SITE-QUALITY-PHASE1-RESULT.json`
- `docs/SITE-QUALITY-PHASE1-RESULT.md`
- `docs/SITE-QUALITY-PHASE1.md`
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
- `mobile/scripts/configure-normal-build.mjs`
- `mobile/scripts/prepare-normal-android.mjs`
- `mobile/scripts/verify-normal-web.mjs`
- `mobile/src/main.mjs`
- `mobile/tests/reviewer-ui.cjs`
- `package.json`
- `privacy.html`
- `real-estate-registration.html`
- `scripts/canonical-redirects.htaccess`
- `scripts/phase1-baseline.json`
- `scripts/phase1-live-request.json`
- `scripts/phase1-placement-request.json`
- `scripts/place-phase1.py`
- `scripts/prepare-release.cjs`
- `scripts/verify-phase1-live.py`
- `service-worker.js`
- `sources.html`
- `study-method.html`
- `tests/browser.cjs`
- `tests/guides-browser.cjs`
- `tests/site-quality-live.cjs`
- `tests/site-quality.cjs`
- `tests/test_phase1_placement.py`

機械可読の全95件ハッシュ・配置/Play読み戻し結果は[SITE-QUALITY-PHASE1-RESULT.json](SITE-QUALITY-PHASE1-RESULT.json)に保存。
