# 司法書士PASS：読み物コンテンツ追加と配置手順

2026-12-09。作業は `codex/store-apps-preparation`（下書きPR #1）だけ。本番配置・DNS/SSL変更・AdSense再審査リクエストは実行していない。

## 追加するページ

| ファイル | 内容 |
| --- | --- |
| `guides.html` | 全記事の入口。サービス・試験の案内と科目別の記事を一覧にする |
| `about.html` | 特徴、教材の使い分け、WebとAndroidの違い、履歴の扱い |
| `how-to-use.html` | テキスト→演習→解説→復習、過去問原本、再開とバックアップ |
| `install.html` | Webの利用とホーム画面追加、テスト配信中のAndroid導入・更新 |
| `exam.html` | 受験資格、科目・形式、2026年度の日程・人数・基準点、合格率の読み方 |
| `study-method.html` | 実体法と登記の往復、誤答分類、記述式、週の計画と直前期 |
| `civil-law.html` | 民法：当事者・時点・要件と効果、登記との関連 |
| `real-estate-registration.html` | 不動産登記法：登記記録、申請の要素、順序、記述式の点検 |
| `company-commercial-registration.html` | 会社法・商業登記法：会社の前提、意思決定、役員変更、登記 |
| `constitution.html` | 憲法：人権と統治、判例の事案・判断理由・結論の整理 |
| `criminal-law.html` | 刑法：行為・認識・結果、未遂・共犯、改正への注意 |
| `civil-procedure.html` | 民事訴訟法：主体と手続、主張と証拠、終了と効力 |
| `execution-preservation.html` | 民事執行法・民事保全法：実現と暫定保護、三者関係 |
| `deposit-scrivener.html` | 供託法・司法書士法：供託の目的と払渡し、資格・登録・義務 |

姉妹サイトの試験概要・勉強法・民法・使い方・インストール記事を読み、独立した記事、見出し、具体例、次の学習先という構成を参考にした。文章の転用はせず司法書士用に作成。各記事には目次、確認日、編集主体、出典、関連記事、学習ホームへ戻るリンクがある。JavaScriptやログインなしで本文を読める。

試験の数値と法令の出典・確認箇所は [確認記録](READING-CONTENT-SOURCES-2026-12-09.json) に記載。2026年度の人数・日程・点数は2026年度の実績と明記。約4.84%は724÷14,960×100を四捨五入した本サイトの算出値。未確認の2027年度予定や必要学習時間は掲載していない。中央の受験案内PDFの本文取得はタイムアウトしたため、未確認部分からの引用はせず、HTML・FAQ・最終結果PDFで確認した内容だけを使用した。

Android版はテスト配信段階で、参加者以外にはストアページが表示されないことを明記。アプリのビルド・教材固定コミット・購入設定は変更しない。

## 検証と配布物

基本手順は [XSERVER-UPDATE.md](XSERVER-UPDATE.md) のとおり。

```sh
npm run prepare:release
npm test
npm run test:browser
npm run package:xserver
```

- `npm test` は教材・ID・順序・履歴・再開位置の既存検査と、新記事のリンク・アンカー・配置リスト・オフライン一覧・サイトマップ検査を含む。
- 実ブラウザ検査は既存の解答・保存・再開・オフラインに加え、トップ→記事→ホームでの履歴保持、14ページの360px/1280px表示、JavaScript無効時の本文・出典表示を確認する。
- CI `Verify learning app` はPlaywright/Chromiumを用意して同じ検査を行い、公開処理をせず `shihoshoshi-xserver-static` を保存する。`shihoshoshi-reading-screenshots` は画面確認用。
- 手元の制限環境ではローカルHTTP待受・Chromium起動がEPERMで失敗したため、ブラウザの結果はCIの実行結果で判断する。
- `prepare:release` は追加ページ本文とCSSもハッシュに含め、オフラインキャッシュを更新する。生成した `service-worker.js` の手編集はしない。
- 最終配置用は、この変更を反映したコミットの**成功したCI成果物**を使う。ローカル作業中の `sourceDirty:true` の候補は最終配置用としない。CIのmanifestでコミットと `sourceDirty:false` を確認する。

## 配置するファイル：新規17件＋更新2件

**新規予定17件：** 上のHTML14件、`guides.css`、`sitemap.xml`、`robots.txt`。

**更新2件：** `index.html`（案内リンクとCSS参照）、`service-worker.js`（生成されたキャッシュ一覧・名前）。

管理対象の全体は78件から95件へ増える。`scripts/reading-pages.json`、`scripts/assets.json`、`scripts/xserver-files.json`、検証コード、文書、CIの設定はソース管理用で、公開フォルダへ置かない。既存の教材、問題データ、プライバシーページ、アイコン画像、認証サーバーは今回の更新対象ではない。

### ここで止める：配置は別途の実行指示後

1. PR #1の対象コミットと成功CIの実行番号を固定し、Artifactsの `shihoshoshi-xserver-static` を取得する。中の `site/` が公開ファイル、manifestやZIPは管理用。コミット・95件・`sourceDirty:false`・各ファイルのSHA-256を確認する。
2. xs968799 / sv17319、`/home/xs968799/shihoshoshipass.com/public_html/` と確認する。ユーザー管理の接続手段を使い、認証情報はチャットへ書かない。xs366651・行政書士サイトは対象外。
3. `XSERVER-UPDATE.md` に従い、公開外の `/home/xs968799/.pass-placement/<日時>-<コミット>/` へ変更前のファイル・一覧・ハッシュを保存する。新規予定の名前でも既存ファイルがあれば保存して差分を確認し、未存在ならその旨を記録する。バックアップを読み戻して一致を確かめる。
4. 既存の残り76件が候補manifestと一致することを読み取り照合する。食い違いがあれば他の本番ファイルで埋め合わせず、差分を報告して止める。全95件を機械的に上書きする手順ではない。
5. 新しい `guides.css` と14ページを先に配置する。続いて `sitemap.xml`・`robots.txt`、その後 `index.html`、最後に `service-worker.js`。ZIP・manifest・文書・ソース管理用ファイルは公開フォルダへ置かない。
6. HTTPSの全件ハッシュ照合を行う。

   ```sh
   python3 scripts/verify-xserver-release.py release/xserver/manifest.json --output release/xserver/https-check.json
   ```

7. 本体・wwwのHTTPS、トップから14ページへのリンク、目次、出典、関連記事、ホームへの帰還を確認する。通常タブでは解答履歴・途中位置を維持したまま更新・再開できることを確認する。新しいプライベートタブでも記事が読めることを確認し、通常タブのデータは消さない。
8. 既存の過去問、`app-icons`、プライバシー、`pass-review/healthz` の確認を行い、コミット・ファイルハッシュ・配置時刻・バックアップ先・結果を記録する。AdSense再審査はこの確認後にユーザーが別途行う。

## 問題時の切り戻し

配置を止め、更新した既存2件をバックアップへ戻す。トップを戻し、サービスワーカーは最後に戻して旧キャッシュが使えることを確認する。新規予定のファイルでも元があった場合はバックアップを復元する。元がなかったファイルの自動削除は行わず、残存一覧を記録して扱いを別途判断する。新規記事が残っても、旧トップの導線と旧キャッシュへ復元したことを確認する。

復元後は旧manifestに基づくHTTPS・教材・保存履歴を再確認する。Webコンテンツの切り戻しにDNS・SSL変更、サーバー設定削除、契約解約、PRマージは必要ない。
