---
status: in-progress
created: 2026-11-28
---

# SHA で固定したマーケットプレイスでの、プラグインの更新の確かめ

<a name="related"></a>

## 関連

- きっかけ: 作者の dotfiles の [kado-ta/dotfiles#161](https://github.com/kado-ta/dotfiles/pull/161)。SHA を変えた後に local スコープのプラグインが入れ替わることを「まだ試していない」と書いている。
- 反映先の候補: [maintenance.md の版を上げる手順](../../runbooks/maintenance.md#bump)の最後の項目（自分の settings の SHA の固定を更新する）
- パスの規則の確かめ: [research-path-escape.md](research-path-escape.md)

<a name="questions"></a>

## 問い

1. settings の `extraKnownMarketplaces.workbook-intake.source.ref` を変えた後（`autoUpdate: false`）、Claude Code を起動し直すだけで、マーケットプレイスの複製は新しい SHA に動くか。`claude plugin marketplace update workbook-intake` が要るか。
2. `claude plugin update workbook-intake@workbook-intake --scope local` は、新しい版に入れ替えるか。マーケットプレイスを自分で取り直すか。
3. 入れ替えた後、`installed_plugins.json` のそのプロジェクトの記録の `version`・`gitCommitSha`・`installPath` は新しい版を指すか。ほかのプロジェクトの記録は変わらないか。

<a name="docs-findings"></a>

## ドキュメントで分かったこと（2026-11-28）

- 更新を判定するのは、計算した版。`plugin.json` の `version` が優先される（[plugins/loading](https://code.claude.com/docs/en/plugins/loading.md)）。版を変えずに `ref` だけを動かしても、利用者はキャッシュのまま: "a ref that moves without a version change leaves users on the cached copy."（[host-marketplace](https://code.claude.com/docs/en/plugins/host-marketplace.md)）。runbook が版を上げると書いているのは、これと合っている。
- キャッシュの場所は `cache/<marketplace>/<plugin>/<version>/`。
- `claude plugin update` の `--scope` は、省くと local・project・user・managed の順で自動で選ばれる（2.1.281 より前は `user`）。`claude plugin uninstall` の `--scope` は、省くと `user` になる（[plugins/cli-reference](https://code.claude.com/docs/en/plugins/cli-reference.md)）。
- `claude plugin update` がマーケットプレイスを先に取り直すかは、書かれていない（`install` は取り直すと書かれている）。`autoUpdate` を切ったマーケットプレイスは、`/plugin marketplace update <name>` か `claude plugin update` で変更を受け取る、とある。
- `installed_plugins.json` は、ドキュメントでは `scope`・`installPath`・`version` を記録するとある。手元の記録には `gitCommitSha` もあった（2026-11-28 に確かめた。ドキュメントには書かれていない）。

手順 A の後に、続けて調べたこと（2026-11-28）:

- 宣言の取得元が変わったとき: "A declared marketplace whose source changed in settings: Claude Code re-fetches it from the new source"。動くのはセッションが始まった後の裏の処理: "After the session starts, Claude Code checks the declared marketplaces in the background."（[plugins/loading](https://code.claude.com/docs/en/plugins/loading.md)）。`ref` だけが変わったときもこれに当たるかは、書かれていない。
- 登録の記録と宣言の食い違い: [plugins/troubleshooting](https://code.claude.com/docs/en/plugins/troubleshooting.md) の "Marketplace "<name>" is added but ignored" に、"Its source doesn't match its extraKnownMarketplaces entry in user or managed settings" という理由があり、そのとき "the marketplace and the plugins installed from it stop loading."。直し方は "re-add the marketplace from the declared source or change the declaration."。手順 A の症状をこれと結びつけるのは推測。結びつくなら、`ref` を変えてから合わせ直すまでのあいだ、そのマーケットプレイスから入れたプラグインは、どのプロジェクトでも読み込まれない。
- `claude plugin marketplace remove`: "When you remove a marketplace from the last scope that declares it, Claude Code also deletes its cache and uninstalls every plugin you installed from it. It also deletes their saved options and secrets and data where it can."（[plugins/cli-reference](https://code.claude.com/docs/en/plugins/cli-reference.md)）。確認の記録も消えうるので、この試験では使わない。
- `claude plugin marketplace add` は、`--scope` を省くとユーザー設定に書く（同じページ）。この試験では使わない。
- `ref` を新しいコミットに動かす手順は、ドキュメントに書かれていない。

<a name="procedure"></a>

## 手順（通常のターミナル）

`~/.claude/plugins` と、ユーザー設定（dotfiles の `claude/settings.json`）に書くので、sandbox の中ではできない。v0.1.0 から v0.1.1 への更新で試す。2 つの版の違いは、`plugin.json` の `version` と runbook だけで、動くコードは同じ。

- 各ブロックは、先頭の行で値を定め直すので、どのターミナルで実行してもよい。1 回目は、手順 A のシェルで変数が空になっていて、試験にならなかった（[1 回目](#results-run-1)）。
- `~/wi-update-test`（git の外）で実行する。git のリポジトリの中で実行すると、マーケットプレイスの場所を取り違えたときに、そのリポジトリの HEAD が出て気づけない。
- 試すあいだは、プラグインを入れたほかのプロジェクトで Claude Code を起動しない。`update-skills.sh` も実行しない。
- 各手順の出力は、言い換えずにそのまま控える。「止めて E へ」とあるところで条件に合わなければ、続けずに手順 E で戻す。
- 確かめ直すときは、手順 R の代わりに `mkdir ~/wi-update-test && cd ~/wi-update-test` で始める（`-p` を付けない）。手順 E はこのフォルダを中身ごと消すので、既にあって `mkdir` が失敗したときは、止める。別の名前にはしない（ほかの手順は `~/wi-update-test` の名前を使う）。中身を確かめて、要らなければ自分で片付けてから始める。手順 R の `mkdir -p` は、1 回目に作ったフォルダを使うためのもの。
- 確かめ直すときの始め方（上の項目）と手順 E は、2 回目の後に、Codex のレビューの指摘（[試験記録](test-report.md#codex-1)の 4・5）で直した。2 回目で実行したのは、直す前の手順 E（外して消した後に複製を確かめ、`$NEW` でなければ `marketplace update` を実行する）。2 回目は複製が `$NEW` だったので、その行は使わなかった。

<a name="procedure-reset"></a>

### R. 1 回目の後始末と、前の状態の控え

1 回目で `~/wi-update-test` に入った 0.1.1 を外し、前の状態を控える。

```sh
OLD=35cc326e8820fc65118c28cc291694c993da7709; NEW=679a619fa814b548ad53217239d1d1e334c58062; M="$HOME/.claude/plugins/marketplaces/workbook-intake"; S="$HOME/dotfiles/claude/settings.json"; C="$HOME/.claude/plugins/cache/workbook-intake/workbook-intake"
mkdir -p ~/wi-update-test && cd ~/wi-update-test
claude plugin uninstall workbook-intake@workbook-intake --scope local --keep-data
jq --arg p "$PWD" '[.plugins["workbook-intake@workbook-intake"][] | select(.projectPath == $p)] | length' ~/.claude/plugins/installed_plugins.json   # 0 であること
grep -c "$NEW" "$S"                                     # 1 であること
git -C ~/dotfiles status --short claude/settings.json   # 何も出ないこと
git -C "$M" rev-parse --show-toplevel HEAD              # 1 行目が $M、2 行目が $NEW であること
ls "$C"; stat -f '%Sm %N' "$C"/*                        # キャッシュのフォルダと更新時刻
```

<a name="procedure-old"></a>

### A. 固定を v0.1.0 に戻す（準備）

```sh
OLD=35cc326e8820fc65118c28cc291694c993da7709; NEW=679a619fa814b548ad53217239d1d1e334c58062; M="$HOME/.claude/plugins/marketplaces/workbook-intake"; S="$HOME/dotfiles/claude/settings.json"; C="$HOME/.claude/plugins/cache/workbook-intake/workbook-intake"
cd ~/wi-update-test
sed -i '' "s/$NEW/$OLD/" "$S"
grep -c "$OLD" "$S"                                     # 1 であること。0 なら止めて E へ
git -C ~/dotfiles diff --stat claude/settings.json      # 1 file changed, 1 insertion(+), 1 deletion(-)
claude plugin marketplace update workbook-intake
git -C "$M" rev-parse --show-toplevel HEAD              # 2 行目が $OLD であること。違えば A2 へ
```

<a name="procedure-old-restart"></a>

### A2. 起動し直して、宣言した ref に合わせて取り直すかを見る

2 回目では、手順 A の `marketplace update` が `Marketplace 'workbook-intake' not found` で失敗し、HEAD は `$NEW` のままだった（[2 回目](#results-run-2)）。そのときだけ行う。

```sh
M="$HOME/.claude/plugins/marketplaces/workbook-intake"
cd ~/wi-update-test
claude plugin marketplace list | grep -A1 '• workbook-intake$'   # A2-1（起動の前）
```

続けて、`~/wi-update-test` で `claude` を対話で起動する。入力欄が出たら `/exit` で閉じ、次を実行する。

```sh
M="$HOME/.claude/plugins/marketplaces/workbook-intake"
git -C "$M" rev-parse --show-toplevel HEAD              # A2-2。2 行目が $OLD なら B へ。違えば A3 へ
jq '.["workbook-intake"] | {ref: .source.ref, lastUpdated}' ~/.claude/plugins/known_marketplaces.json
claude plugin marketplace list | grep -A1 '• workbook-intake$'
```

<a name="procedure-old-wait"></a>

### A3. セッションを長めに開いて、裏の取り直しを待つ

ドキュメントでは、宣言を確かめるのは、セッションが始まった後の裏の処理。A2 の起動は 3 秒で閉じたので、その前に終わった見込みがある。

```sh
M="$HOME/.claude/plugins/marketplaces/workbook-intake"
cd ~/wi-update-test
claude plugin marketplace list | grep -n -A1 'workbook-intake'          # A3-1（記号に頼らずに探す）
claude plugin list 2>&1 | grep -n -B1 -A3 'workbook-intake'             # A3-2（ignored などの表示があるか）
```

続けて、`~/wi-update-test` で `claude` を対話で起動し、`hi` とだけ送る。返事が来てから 1 分以上待ち、`/exit` で閉じる。その後に次を実行する。

```sh
M="$HOME/.claude/plugins/marketplaces/workbook-intake"
git -C "$M" rev-parse --show-toplevel HEAD              # A3-3。2 行目が $OLD なら B へ。違えば止めて E へ
jq '.["workbook-intake"] | {ref: .source.ref, lastUpdated}' ~/.claude/plugins/known_marketplaces.json
claude plugin marketplace list | grep -n -A1 'workbook-intake'
claude plugin list 2>&1 | grep -n -B1 -A3 'workbook-intake'
```

<a name="procedure-install"></a>

### B. 試験用のプロジェクトに v0.1.0 を入れる（準備）

```sh
OLD=35cc326e8820fc65118c28cc291694c993da7709; NEW=679a619fa814b548ad53217239d1d1e334c58062; M="$HOME/.claude/plugins/marketplaces/workbook-intake"; S="$HOME/dotfiles/claude/settings.json"; C="$HOME/.claude/plugins/cache/workbook-intake/workbook-intake"
cd ~/wi-update-test && claude plugin install workbook-intake@workbook-intake --scope local
jq --arg p "$PWD" '.plugins["workbook-intake@workbook-intake"][] | select(.projectPath == $p)' ~/.claude/plugins/installed_plugins.json   # version が 0.1.0、gitCommitSha が $OLD であること。違えば止めて E へ
stat -f '%Sm %N' "$C"/*                                 # 手順 R の時刻と比べる（0.1.0 を作り直したか）
```

<a name="procedure-restart"></a>

### C. 固定を v0.1.1 に戻し、起動し直すだけで動くかを見る（問い 1）

```sh
OLD=35cc326e8820fc65118c28cc291694c993da7709; NEW=679a619fa814b548ad53217239d1d1e334c58062; M="$HOME/.claude/plugins/marketplaces/workbook-intake"; S="$HOME/dotfiles/claude/settings.json"; C="$HOME/.claude/plugins/cache/workbook-intake/workbook-intake"
cd ~/wi-update-test
sed -i '' "s/$OLD/$NEW/" "$S"
grep -c "$NEW" "$S"                                     # 1 であること
git -C ~/dotfiles status --short claude/settings.json   # 何も出ないこと（元に戻った）
git -C "$M" rev-parse --show-toplevel HEAD              # C-1（$OLD のはず）
claude plugin marketplace list | grep -n -A1 'workbook-intake'          # C-2（食い違いのあいだは出ない見込み）
claude plugin update workbook-intake@workbook-intake --scope local      # C-3（起動し直す前の更新。問い 2）
jq --arg p "$PWD" '.plugins["workbook-intake@workbook-intake"][] | select(.projectPath == $p)' ~/.claude/plugins/installed_plugins.json
git -C "$M" rev-parse --show-toplevel HEAD              # C-4（C-3 の後）
```

続けて、`~/wi-update-test` で `claude` を対話で起動し、`hi` とだけ送る。返事が来てから 1 分以上待ち、`/exit` で閉じる（A3 で、短い起動では取り直さず、開いたままにすると取り直した）。その後に次を実行する。

```sh
M="$HOME/.claude/plugins/marketplaces/workbook-intake"
git -C "$M" rev-parse --show-toplevel HEAD              # C-5。2 行目が $NEW なら D へ。違えば止めて E へ
jq '.["workbook-intake"] | {ref: .source.ref, lastUpdated}' ~/.claude/plugins/known_marketplaces.json
```

<a name="procedure-update"></a>

### D. 更新する（問い 2・3）

```sh
OLD=35cc326e8820fc65118c28cc291694c993da7709; NEW=679a619fa814b548ad53217239d1d1e334c58062; M="$HOME/.claude/plugins/marketplaces/workbook-intake"; S="$HOME/dotfiles/claude/settings.json"; C="$HOME/.claude/plugins/cache/workbook-intake/workbook-intake"
cd ~/wi-update-test && claude plugin update workbook-intake@workbook-intake --scope local
git -C "$M" rev-parse --show-toplevel HEAD              # D-1
jq --arg p "$PWD" '.plugins["workbook-intake@workbook-intake"][] | select(.projectPath == $p)' ~/.claude/plugins/installed_plugins.json
jq --arg p "$PWD" '.plugins["workbook-intake@workbook-intake"][] | select(.projectPath != $p)' ~/.claude/plugins/installed_plugins.json
ls "$C"
```

最新だと言われて `0.1.0` のままなら、`claude plugin marketplace update workbook-intake` を実行してから、上のブロックをもう一度実行する（D-2）。

<a name="procedure-cleanup"></a>

### E. 片付け

```sh
OLD=35cc326e8820fc65118c28cc291694c993da7709; NEW=679a619fa814b548ad53217239d1d1e334c58062; M="$HOME/.claude/plugins/marketplaces/workbook-intake"; S="$HOME/dotfiles/claude/settings.json"; C="$HOME/.claude/plugins/cache/workbook-intake/workbook-intake"
grep -q "$OLD" "$S" && sed -i '' "s/$OLD/$NEW/" "$S"   # v0.1.0 のままなら戻す
grep -c "$NEW" "$S"                                     # 1 であること
git -C ~/dotfiles status --short claude/settings.json   # 何も出ないこと
git -C "$M" rev-parse --show-toplevel HEAD              # E-1。2 行目が $NEW であること
jq '.["workbook-intake"].source.ref' ~/.claude/plugins/known_marketplaces.json   # E-2。$NEW であること
```

E-1 か E-2 が `$NEW` でないとき（手順 A3 から D のあいだでやめたとき）は、`~/wi-update-test` で `claude` を対話で起動し、`hi` とだけ送る。返事が来てから 1 分以上待ち、`/exit` で閉じてから、E-1 と E-2 をもう一度実行する。`claude plugin marketplace update` は使わない（宣言と登録の記録が食い違うあいだは `not found` で失敗する。[2 回目](#results-run-2)の手順 A）。両方が `$NEW` になってから、次を実行する。

```sh
C="$HOME/.claude/plugins/cache/workbook-intake/workbook-intake"
cd ~/wi-update-test && claude plugin uninstall workbook-intake@workbook-intake --scope local --keep-data && cd ~ && rm -rf ~/wi-update-test   # 外せたときだけ消す
jq '.plugins["workbook-intake@workbook-intake"]' ~/.claude/plugins/installed_plugins.json   # 手順 R の時点と同じこと
ls "$C"
```

<a name="reading"></a>

## 結果の読み方

| 観察 | 意味 | runbook への反映の案 |
| --- | --- | --- |
| C-3 で `0.1.1` に入れ替わった | `plugin update` が、食い違いのあいだも自分で取り直す | `ref` を変えた後は `plugin update` だけでよい |
| C-3 が失敗したか `0.1.0` のまま、C-5 が `$NEW`、D で入れ替わった | 宣言に合わせるのは、開いたままのセッションの裏の処理。その後に `plugin update` が要る | 「起動し直して 1 分以上開き、`marketplace list` が新しい SHA を示してから `plugin update`」と書く |
| D-2 で初めて入れ替わった | 取り直した後も、さらに `marketplace update` が要る | `claude plugin marketplace update workbook-intake` も手順に入れる |
| D の記録が `0.1.1`・`$NEW`・`.../0.1.1` | `installed_plugins.json` で入れ替わりを確かめられる | 確かめ方として `jq` の行を書く |
| ほかのプロジェクトの記録が手順 R と同じ | local スコープは、プロジェクトごとに更新が要る | 入れたプロジェクトごとに `plugin update --scope local` を行う、と書く |

<a name="results"></a>

## 結果

<a name="results-before"></a>

### 手順 0（1 回目、2026-11-28）

ほかのプロジェクトのパスは伏せた。ほかは言い換えていない。

| 項目 | 結果 |
| --- | --- |
| `claude --version` | `2.1.332 (Claude Code)` |
| dotfiles の `claude/settings.json` | 変更なし。`$NEW` は 1 か所 |
| 複製の HEAD | `679a619fa814b548ad53217239d1d1e334c58062`（`$NEW`） |
| `claude plugin marketplace list` | `workbook-intake` / `Source: GitHub (kado-ta/workbook-intake@679a619fa814b548ad53217239d1d1e334c58062)` |
| `installed_plugins.json` | ほかのプロジェクトの 1 件だけ。`scope: local`、`version: 0.1.1`、`gitCommitSha: $NEW`、`installPath: .../cache/workbook-intake/workbook-intake/0.1.1` |
| キャッシュ | `0.1.0/` と `0.1.1/` |

試験の前から、キャッシュに `0.1.0/` があった（前に 0.1.0 を入れたときの残りと推測する）。そのため、手順 E で `0.1.0/` が残っていても、試験で残ったとは言えない。手順 B の `install` が既にあるフォルダを作り直すかどうかは、手順 R と B のフォルダの更新時刻で見る。

<a name="results-run-1"></a>

### 1 回目の手順 A〜D（2026-11-28、無効）

- 手順 A の `sed` が `sed: first RE may not be empty` で失敗した。そのシェルでは `$NEW` が空だった。同じブロックの `git -C "$M" rev-parse HEAD` が出した `679a619…` は、`$M` も空で、カレントディレクトリ（このリポジトリ。HEAD がたまたま同じ `679a619…`）を見たものと推測する。`~/wi-update-test` に移った後は、同じ行が `fatal: not a git repository` になった。
- そのため `ref` は変わらなかった（手順 C の `git status --short` は何も出さなかった。2026-11-28 に Claude からも、`$NEW` が 1 か所、`$OLD` が 0 か所で、複製は `$M` のリポジトリの `$NEW` であることを確かめた）。手順 B で入ったのは 0.1.1（`gitCommitSha: $NEW`、`installPath: .../0.1.1`）。手順 C・D は試験になっていない。D は、`marketplace update` の前も後も `already at the latest version (0.1.1)` だった。
- それでも分かったこと: キャッシュに `0.1.1/` があるとき、別のプロジェクトに local で入れると、同じ `installPath` を指す記録が、プロジェクトごとに 1 件増える。ほかのプロジェクトの記録は変わらなかった。
- 手順の直し: 各ブロックの先頭で値を定め直す。git の外の `~/wi-update-test` で実行する。`--show-toplevel` で、どのリポジトリの HEAD かも出す。1 回目の後始末として、手順 R を足した。

<a name="results-run-2"></a>

### 2 回目（2026-11-28）

手順 R:

| 項目 | 結果 |
| --- | --- |
| `uninstall --scope local --keep-data` | `✔ Uninstalled plugin: workbook-intake (scope: local)` |
| 試験用のプロジェクトの記録 | 0 件 |
| dotfiles の `claude/settings.json` | 変更なし。`$NEW` は 1 か所 |
| 複製 | `--show-toplevel` が `$M`、HEAD が `$NEW` |
| キャッシュ | `0.1.0`（`Nov 26 20:02:32 2026`）、`0.1.1`（`Nov 27 03:21:46 2026`） |

`stat` の時刻は日本時間。`0.1.1` の時刻は、ほかのプロジェクトの記録の `installedAt`（`2026-11-26T18:21:46.297Z`）と同じ時点。

手順 A:

| 項目 | 結果 |
| --- | --- |
| `sed` の後 | `$OLD` が 1 か所。`git diff --stat` は `1 file changed, 1 insertion(+), 1 deletion(-)` |
| `claude plugin marketplace update workbook-intake` | `✘ Failed to update marketplace(s): Marketplace 'workbook-intake' not found. Available marketplaces: claude-plugins-official, understand-anything, crit, cursor-plugins, anthropic-plugin-directory` |
| 複製 | `--show-toplevel` が `$M`、HEAD は `$NEW` のまま |
| `known_marketplaces.json`（Claude が読み取りで確かめた） | `workbook-intake` は残っていて、`source.ref` は `$NEW`、`lastUpdated` は `2026-11-28T10:30:39.374Z`（1 回目の `marketplace update` の時点）。ファイルの更新時刻も同じ |

読み取り: settings で宣言した取得元（`ref: $OLD`）と、登録の記録の取得元（`ref: $NEW`）が食い違うと、CLI はその登録を使わず、`marketplace update` の対象にもしない。`ref` を変えたことを、`marketplace update` では反映できない。宣言に合わせて取り直すのは、Claude Code の起動のときと推測する（手順 A2 で見る）。

手順 A2:

| 項目 | 結果 |
| --- | --- |
| A2-1（起動の前）の `marketplace list \| grep -A1 '• workbook-intake$'` | 何も出なかった |
| `claude` の対話の起動 | 起動して `/exit` で閉じた（シェルの表示で 3 秒） |
| A2-2 の複製 | `--show-toplevel` が `$M`、HEAD は `$NEW` のまま |
| `known_marketplaces.json` | `ref: $NEW`、`lastUpdated: 2026-11-28T10:30:39.374Z`（変わらず） |
| 起動の後の `marketplace list \| grep -A1 '• workbook-intake$'` | 何も出なかった |

読み取り:

- 短い起動では、宣言した `ref` に合わせて取り直さなかった。起動の後に裏で取り直すのなら、3 秒で閉じたためにその前に終わった見込みもある（確かめていない）。
- 食い違いのあいだ、`marketplace list` に `workbook-intake` は出ない見込み。`grep` の記号（`•`）が当たらなかった見込みも残るので、絞らない出力で確かめる。
- 手順 A2 の条件により、B に進まずに A3 を足した。
- 後で分かった誤り: `marketplace list` の出力は、パイプに通すと項目の記号が `•` ではなく `❯` になる（A3 の出力）。A2 の `grep '• workbook-intake$'` は当たらないので、A2 の「何も出なかった」は使えない。A3-1 で、記号に頼らない `grep` で確かめ直した。

手順 A3:

| 項目 | 結果 |
| --- | --- |
| A3-1（起動の前）の `marketplace list \| grep -n -A1 'workbook-intake'` | 何も出なかった |
| A3-2（起動の前）の `claude plugin list` | `❯ workbook-intake@workbook-intake` / `Version: 0.1.1` / `Scope: local` / `Status: ✘ disabled` |
| `claude` の対話の起動 | `hi` を送り、返事の後に待ってから `/exit`（シェルの表示で 3 分 2 秒） |
| A3-3 の複製 | `--show-toplevel` が `$M`、HEAD が `$OLD` |
| `known_marketplaces.json` | `ref: $OLD`、`lastUpdated: 2026-11-28T10:41:06.695Z` |
| 起動の後の `marketplace list` | `❯ workbook-intake` / `Source: GitHub (kado-ta/workbook-intake@35cc326e8820fc65118c28cc291694c993da7709)` |
| 起動の後の `claude plugin list` | A3-2 と同じ |

読み取り:

- 問い 1（`$NEW` から `$OLD` への向き）: `ref` を変えると、宣言と登録の記録が食い違うあいだ、マーケットプレイスは `marketplace list` から消え、`marketplace update` でも反映できない。開いたままのセッションの裏の処理が、宣言した `ref` に取り直した。3 秒の起動（A2）では取り直さなかった。何秒で動くか、メッセージを送ることが要るかは見分けていない。
- `claude plugin list` の `✘ disabled` は、取り直しの前と後で同じだった。このプロジェクト（`~/wi-update-test`）では有効にしていない、という意味と推測する。食い違いのあいだ、ほかのプロジェクトでプラグインの読み込みが止まるか（troubleshooting の "added but ignored"）は、この出力からは分からない。

手順 B:

| 項目 | 結果 |
| --- | --- |
| `install --scope local` | `✔ Installed plugin: workbook-intake@workbook-intake (scope: local)` |
| 試験用のプロジェクトの記録 | `version: 0.1.0`、`gitCommitSha: $OLD`、`installPath: .../cache/workbook-intake/workbook-intake/0.1.0`、`installedAt: 2026-11-28T10:45:51.117Z` |
| キャッシュの時刻 | `0.1.0` が `Nov 28 19:45:51 2026`（手順 R では `Nov 26 20:02:32 2026`）。`0.1.1` は変わらず |

読み取り: `install` は、既にある同じ版のフォルダ（`0.1.0/`）を、入れた時点（`installedAt` と同じ）で書き直した。作り直したのか上書きしたのかは見分けていない。

手順 C（起動し直す前）:

| 項目 | 結果 |
| --- | --- |
| `sed` の後 | `$NEW` が 1 か所。`git status --short` は何も出さない |
| C-1 の複製 | `--show-toplevel` が `$M`、HEAD は `$OLD` |
| C-2 の `marketplace list \| grep -n -A1 'workbook-intake'` | 何も出なかった |
| C-3 の `plugin update --scope local` | `Checking for updates for plugin "workbook-intake@workbook-intake" at local scope…` / `✘ Failed to update plugin "workbook-intake@workbook-intake": Plugin "workbook-intake" not found` |
| 試験用のプロジェクトの記録 | 変わらず（`version: 0.1.0`、`gitCommitSha: $OLD`） |
| C-4 の複製 | HEAD は `$OLD` のまま |

読み取り:

- 逆の向き（`$OLD` から `$NEW`）でも、`ref` を変えた直後は、マーケットプレイスが `marketplace list` から消えた。
- 問い 2: 宣言と登録の記録が食い違うあいだ、`plugin update` はマーケットプレイスを取り直さず、`Plugin "workbook-intake" not found` で失敗する。`ref` を変えた直後に `plugin update` だけを実行しても、更新できない。

手順 C（起動し直した後。セッションは手順のとおりに開いたと見なす。長さは出力に残っていない）:

| 項目 | 結果 |
| --- | --- |
| C-5 の複製 | `--show-toplevel` が `$M`、HEAD が `$NEW` |
| `known_marketplaces.json` | `ref: $NEW`、`lastUpdated: 2026-11-28T10:46:55.573Z` |

読み取り: 問い 1 は、両方の向きで同じだった。開いたままのセッションの裏の処理が、宣言した `ref` に取り直す。

手順 D（ほかのプロジェクトのパスは伏せた）:

| 項目 | 結果 |
| --- | --- |
| `plugin update --scope local` | `Checking for updates for plugin "workbook-intake@workbook-intake" at local scope…` / `✔ Plugin "workbook-intake" updated from 0.1.0 to 0.1.1 for scope local (~/wi-update-test). Restart to apply changes.` |
| D-1 の複製 | HEAD が `$NEW` |
| 試験用のプロジェクトの記録 | `version: 0.1.1`、`gitCommitSha: $NEW`、`installPath: .../0.1.1`。`installedAt` は `2026-11-28T10:45:51.117Z` のまま、`lastUpdated` が `2026-11-28T10:49:31.743Z` |
| ほかのプロジェクトの記録 | 手順 R と同じ（`version: 0.1.1`、`gitCommitSha: $NEW`、`lastUpdated: 2026-11-26T18:21:46.297Z`） |
| キャッシュ | `0.1.0/` と `0.1.1/` |
| D-2（`marketplace update` の後の再実行） | 要らなかった |

読み取り:

- 問い 2: 宣言に合わせて取り直した後なら、`plugin update --scope local` が新しい版に入れ替える。`marketplace update` は要らなかった。新しい版が効くのは、起動し直した後（出力の `Restart to apply changes.`）。
- 問い 3: そのプロジェクトの記録の `version`・`gitCommitSha`・`installPath` が新しい版を指し、`installedAt` は残る。ほかのプロジェクトの記録は書き換えなかった。そのプロジェクトはもともと `0.1.1` だったので、古い版のプロジェクトが残ることは直接は見ていない。記録がプロジェクトごとで、更新が今のプロジェクトの記録だけを書き換えたことから、入れたプロジェクトごとに更新が要ると推測する。

手順 E:

| 項目 | 結果 |
| --- | --- |
| dotfiles の `claude/settings.json` | `$NEW` が 1 か所（C で戻していたので `sed` は動かなかった）。Claude からも、`$NEW` が 1 か所、`$OLD` が 0 か所、`git status --short` が何も出さないことを確かめた |
| `uninstall --scope local --keep-data` | `✔ Uninstalled plugin: workbook-intake (scope: local)` |
| `~/wi-update-test` | 消えた（`ls` が `No such file or directory`） |
| 複製 | HEAD が `$NEW` |
| `installed_plugins.json` | ほかのプロジェクトの 1 件だけで、手順 R と同じ |
| キャッシュ | `0.1.0/` と `0.1.1/`。外した後も `0.1.0/` は残った |
| `known_marketplaces.json`（Claude が読み取りで確かめた） | `ref: $NEW`、`lastUpdated: 2026-11-28T10:49:31.687Z` |

`known_marketplaces.json` の `lastUpdated` は、手順 D の `plugin update` と同じ時刻に変わっていた。宣言と登録の記録が合っているときは、`plugin update` がマーケットプレイスの記録も更新すると推測する。

<a name="conclusion"></a>

## まとめ（Claude Code 2.1.332）

確かめたこと:

1. settings の `ref` を変えると、宣言と登録の記録（`known_marketplaces.json`）が食い違う。そのあいだ、マーケットプレイスは `claude plugin marketplace list` から消え、`claude plugin marketplace update workbook-intake` は `Marketplace 'workbook-intake' not found`、`claude plugin update` は `Plugin "workbook-intake" not found` で失敗する。両方の向きで同じ。
2. 対話のセッションを開いたままにすると（メッセージを 1 つ送り、1 分以上待った）、裏の処理が宣言した `ref` に取り直す。3 秒で閉じたセッションでは取り直さなかった。
3. 取り直した後に、入れたプロジェクトで `claude plugin update workbook-intake@workbook-intake --scope local` を実行すると、新しい版に入れ替わる。`installed_plugins.json` のそのプロジェクトの記録の `version`・`gitCommitSha`・`installPath` が新しい版を指す。効くのは起動し直した後。
4. 同じ版のキャッシュがあるところへ `install` すると、そのフォルダを書き直す。local スコープで外しても、使われなくなった版のキャッシュは残る。

確かめていないこと:

- 食い違いのあいだ、ほかのプロジェクトでプラグインの読み込みが止まるか（troubleshooting の "added but ignored" はそう書いている）。
- 裏の取り直しが、起動から何秒で動くか。メッセージを送ることが要るか。
- 古い版のまま残ったプロジェクトがあるとき、ほかのプロジェクトの更新がそれを書き換えないこと（試したプロジェクトはもともと新しい版だった）。

runbook（[版を上げる手順](../../runbooks/maintenance.md#bump)の最後の項目）への反映の案:

1. settings の `ref` を新しい SHA にする。
2. Claude Code を対話で起動し、メッセージを 1 つ送ってから開いたままにし、`claude plugin marketplace list` が `workbook-intake` を新しい SHA で示すまで待つ。示すまでは、`marketplace update` も `plugin update` も `not found` で失敗する。
3. 入れたプロジェクトごとに、`claude plugin update workbook-intake@workbook-intake --scope <入れたスコープ>` を実行する。
4. `installed_plugins.json` のそのプロジェクトの記録で、`version` と `gitCommitSha` を確かめ、そのプロジェクトのセッションを起動し直す。
