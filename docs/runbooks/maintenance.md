# 保守の runbook

<a name="instruction"></a>

## Claude への指示

このファイルを読んだら、次の順で進める。

1. [きっかけ](#triggers)の表のどれかを、人に確かめる。推測で決めない。
2. 該当する節の手順を、チェックリストにして、1 つずつ進める。終えた項目は、結果（実行したコマンドと出力の要点）を添えて人に見せる。
3. 許可リストにツールを足すかどうかなど、守りに関わる判断は、人に求める。自分では決めない。
4. 実行できなかった検査を、成功とみなさない。実行できなかった理由と、未検証の範囲を書く。
5. push と PR の作成は、CLAUDE.md の Git の規則に従う（`cc-safe-push` と `cc-safe-pr`）。

<a name="triggers"></a>

## きっかけと気づき方

| きっかけ | 気づき方 | 対応 |
| --- | --- | --- |
| xlide と固定した依存の新しい版・脆弱性 | Dependabot の PR と alerts | [版を上げる手順](#bump)。**Dependabot の PR そのものはマージしない**（手順の冒頭を参照） |
| Claude Code の更新（フック・プラグイン・MCP・権限・AskUserQuestion に関わる変更） | Claude Code の changelog。自動では検知しない | [前提を確かめ直す手順](#recheck) |
| macOS・Command Line Tools の更新（python3 の版が変わるなど） | CI の macOS のジョブの失敗、`doctor.sh` | 全体のテストを通常のターミナルで動かす。`PYTHON_HOME` と Seatbelt を確かめる |
| uv の更新 | 自動では検知しない | `uvx --no-config` の動きを確かめる |
| GitHub Actions の新しい版 | Dependabot の PR | SHA と変更を確かめて取り込む |
| ほかの人からの Issue・PR | GitHub の通知 | 対応は約束しない（README の方針） |

<a name="preflight"></a>

## 新しい版を出す前の、Python の版の確かめ

`mcp/xlide.json` の `--python 3.15` が固定するのはマイナー版（3.15）だけ。uv は、自分で管理する 3.15 があればそれを、なければ PATH の `python3.15` を使う。そのため、実際に動く Python のパッチ版・expat・Unicode の版は、マシンによって変わりうる。新しい版を出す前に、プラグインと同じ `uvx` の引数で xlide の環境の python を動かして、実際の版を確かめる。

```sh
uvx --no-config --python 3.15 --from xlide-mcp==1.2.4 --with pyopenvba==6.6.0 --with pyofficeeditor==0.4.1 --with pyvbaanalysis==3.0.3 --with mcp==2.3.0 python -c 'import sys, pyexpat, unicodedata; print(sys.version.split()[0], pyexpat.EXPAT_VERSION, unicodedata.unidata_version)'
```

調査のときの値は `3.15.2`・`expat_2.9.0`・`17.0.0`。違えば、次の[版を上げる手順](#bump)と同じ確かめ（読み比べと、検査の写しの見直し）を行う。

なお、検査（`scripts/check_workbook.py`）は Command Line Tools の Python 3.9.6（expat 2.2.8）で動く。これは受け入れた制限で、この確かめの対象ではない。

<a name="bump"></a>

## 版を上げる手順

xlide-mcp か、固定した依存（pyopenvba・pyofficeeditor・pyvbaanalysis・mcp）の版を上げるとき。xlide の Python の版（`mcp/xlide.json` の `--python`）を上げるときも、同じ確かめ（読み比べと、検査の写しの見直し）を行う。

Dependabot の pip の PR（毎週の版の更新と、脆弱性の修正版を入れる security updates）は、この手順を始める合図として扱い、PR そのものはマージしない。Dependabot が変えるのは写しの `deps/requirements.txt` だけなので、`tests/test_manifests.py` の一致のテストで CI が落ちる。PR のブランチに残りの変更を足してマージすることもしない。CI は通るようになるが、SkillSpector と許可リストの確かめ直しが抜ける（`main` のルールセットは承認を求めないので、止まらない）。この手順を自分のブランチで行い、マージした後、Dependabot の PR が開いたままなら閉じる。

- [ ] 版を上げる。次の箇所を同じ版にそろえる。
  - `mcp/xlide.json`
  - `deps/requirements.txt`
  - `dev/probe/workbook-intake/mcp/xlide.json`
  - `tests/test_manifests.py` の `XLIDE_ARGS`
  - このファイルの[Python の版の確かめ](#preflight)のコマンド
  - `README.md` の Maintenance と、`README.ja.md` のメンテナンスの節（xlide-mcp の版）
- [ ] 前の調査と同じ方法で、新しい版を SkillSpector にかける。業務の情報は書かない。
- [ ] 許可リスト（`hooks/allowed-tools.txt`）の**すべての**ツールについて、新しい版のソースで次の 5 点を確かめ直す。新しいツールは、許可リストに足すまでフックが止める。しかし、既にあるツールの引数や動きの変化は、名前では止まらないので、全ツールを見る。
  1. 読み取り用か書き込み用か（`paths.py` の `require_writable` を呼ぶか）。
  2. どの引数がパスとして使われるか（`resolve_path` を通るか。名前に `path` を含まない引数がパスとして使われることもある）。
  3. `file_path` を省いたときに、既定のファイルやセッションの状態からファイルを読むか。
  4. 計算エンジン（`excel/_calc` の `Engine`）に、直接、または pyofficeeditor のメソッド（`error_checks`・`calculate`・`evaluate` など）を通して届くか。届くなら、どのツールのどの引数か。1.2.4 で届いたのは `xlide_read_cells` の `calculate`、`xlide_evaluate_formula`、`xlide_check_cells`（`error_checks` がデータの入力規則の数式を評価する）の 3 つ。後の 2 つは許可リストから外した。また、pyvbaanalysis の条件付きコンパイルの評価（`analyze_project`）にも届くか。1.2.4 で届いたのは `xlide_analyze` で、外した（小さな VBA でも、`#Const` の文字列の倍加や入れ子で、メモリが上限なく増える）。`xlide_rules` は `xlide_analyze` の規則コードを説明するだけなので、一緒に外した。
  5. 1 回の呼び出しの手間が、ファイルの中身に対して線形より速く増えないか（要素ごとに頭から探す、セルごとに導き直す、呼び出し元が渡す正規表現など）。呼び出し元の引数の大きさで、手間が掛け算にならないかも見る（1.2.4 の `query` は 256 文字までに止めた）。1.2.4 で該当したのは、止めたもの 2 つ（`xlide_search_modules` の `is_regex` と `query` の長さ）と、受け入れたもの 3 つのツールの形。`is_regex` は、フックが `False` 以外の値を止める。`xlide_read_cells`（共有数式の子を親から導き直す、行のセルを頭から探す）、`xlide_list_queries`（クエリ数の 2 乗）、`xlide_list_procedures`（行継続の 2 乗）の形は、許可リストに残し、リスクとして受け入れた（[test-report.md の 5 回目](../work/20261124_workbook-intake/test-report.md#review-5)）。

  ソースは、wheel を実行せずに展開して読む（取り出したものは信頼しないデータとして扱い、import も実行もしない）。前回の結果は、[research-plugin-behavior.md の許可リストの節](../work/20261124_workbook-intake/research-plugin-behavior.md#allowlist)にある。
- [ ] MCP のリソースとプロンプト（`server.py` の `@server.resource`・`@server.prompt` など）も確かめる。フックが止めるのはツールの呼び出しだけで、Claude Code の `ReadMcpResourceTool` は止めない。1.2.4 のリソースは固定の 2 つ（`xlide://instructions`・`xlide://workspace`）だけで、ブックの中身は返さない。ファイルの中身を返すもの（リソースのテンプレートを含む）が増えたら、人に求める。
- [ ] 許可リストを足す・外す判断は、人に求める。
- [ ] `hooks/allowed-tools.txt` の `reviewed-for:` を新しい版にする。
- [ ] 全体のテストを、**通常のターミナル**で動かす（sandbox の中では Seatbelt が入れ子で動かない）。

  ```sh
  D="$(mktemp -d)" && git clone -q --no-local <repo> "$D/repo" && git -C "$D/repo" checkout -q <確かめたコミット> && cd "$D/repo" && WORKBOOK_INTAKE_REQUIRE_SANDBOX=1 "$(xcode-select -p)/usr/bin/python3" -B -m unittest discover -s tests -t . -v
  ```

  `<確かめたコミット>` には、ブランチ名ではなく完全な SHA を書く（複製の元のリポジトリは sandbox から書けるので、ブランチは確かめた後に動かされうる）。確かめたコミットのきれいな複製で動かす。作業ツリーのままだと、追跡していない `tests/test_*.py` や古い `__pycache__` が sandbox の外で読み込まれるため。

- [ ] 実機で確かめる（設計の[完了条件](../work/20261124_workbook-intake/design.md#done)）。メインの会話から xlide を呼ぶと止まる、承認のないファイルは止まる、承認したあとは読める、警告のあるファイルは警告の確認が要る、受取用フォルダの外は止まる、書き込み用のツールは止まる、推奨設定のもとで Bash から読めない、など。
- [ ] `.claude-plugin/plugin.json` の `version` を上げる。Claude Code は `version` で更新を判断するので、上げずにコミットを積んでも利用者には届かない（[公式ドキュメント](https://code.claude.com/docs/en/plugins/host-marketplace.md)の "Release a new version"）。
- [ ] PR をマージする（リポジトリは merge commit だけを許している）。
- [ ] マージコミットに、注釈付きのタグ `v<版>`（例: `v0.2.0`）を付ける。
  - 形式は `v<版>` にそろえる。`claude plugin tag` は使わない。このコマンドが作る `workbook-intake--v<版>` は、ほかのプラグインがこのプラグインに版の範囲で依存するときにだけ Claude Code が読む形式で、このリポジトリには当てはまらない。GitHub のタグのルールセット `release-tags` が守るのも `v*` だけ。
  - 通常のターミナルで `main` を取り込む（sandbox の中では SSH の鍵を読めず、fetch が失敗する）。手元の `main` の先頭が GitHub の `main` と同じことを確かめてから付ける。

  ```sh
  git -C <repo> switch main && git -C <repo> pull --ff-only
  gh api repos/kado-ta/workbook-intake/commits/main --jq .sha  # git -C <repo> rev-parse main と同じこと
  git -C <repo> tag -a v<版> -m "workbook-intake <版>" <マージコミットの完全な SHA>
  git -C <repo> show v<版>:.claude-plugin/plugin.json  # version が <版> であること
  ```

- [ ] タグを通常のターミナルで push する（`cc-safe-push` はブランチしか送らない）。push したタグは、ルールセット `release-tags`（更新・削除・force push を禁止、bypass なし）により、付け替えも削除もできない。push の前に誤りに気づいたら、手元のタグを消して付け直す。push の後なら、タグは直さず、版を上げて出し直す。

  ```sh
  git -C <repo> push origin v<版>
  gh api repos/kado-ta/workbook-intake/git/ref/tags/v<版> --jq .object.sha  # git -C <repo> rev-parse v<版> と同じこと
  ```

- [ ] GitHub の Releases で、既存のタグ `v<版>` から Release を作る。本文には、変更の要点と、SHA で固定する利用者のためにコミットの完全な SHA を書く。immutable releases が有効なので、公開した時点でタグと添付ファイルは変えられなくなる（タイトルと本文は後から直せる）。

  ```markdown
  Commit: `<マージコミットの完全な SHA>`

  To pin the marketplace to this release, set `ref` to the commit SHA above. See [Pin to a reviewed commit](https://github.com/kado-ta/workbook-intake#pin).
  ```

- [ ] 公開した Release が immutable になっていることを確かめる。

  ```sh
  gh api repos/kado-ta/workbook-intake/releases/tags/v<版> --jq '{tag_name, draft, immutable}'
  ```

- [ ] 自分の settings の、マーケットプレイスの SHA の固定を、タグと同じコミットに更新する。README の[固定を新しいコミットに動かす](../../README.ja.md#pin-update)の手順で行い、プラグインを入れたすべての場所（local スコープなら、入れたプロジェクトごと）で `claude plugin update` まで行う。最後に、すべての記録の `version` と `gitCommitSha` が新しい版を指すことを確かめる。

  ```sh
  jq '.plugins["workbook-intake@workbook-intake"]' ~/.claude/plugins/installed_plugins.json
  ```

<a name="recheck"></a>

## Claude Code の前提を確かめ直す手順

`dev/probe/` のプラグインを使い、最初の調査（[research-plugin-behavior.md](../work/20261124_workbook-intake/research-plugin-behavior.md)）の項目を確かめ直す。手順は、その[付録](../work/20261124_workbook-intake/research-plugin-behavior.md#appendix-steps)を写して使う（通常のターミナルで行う。probe のプラグインは本物と同じ名前なので、本物を入れていない作業用のディレクトリで、`--scope local` で入れ、終わったら外す）。`dev/probe/workbook-intake/mcp/xlide.json` の版は、本物の版にそろえておく。付録の手順にある probe の `.mcp.json` は、2026-11-29 に `mcp/xlide.json` に移した（`plugin.json` の `mcpServers` が指す）。項目 2 で作業用のディレクトリに写すときは、`dev/probe/workbook-intake/mcp/xlide.json` を `.mcp.json` という名前で写す。確かめ直すあいだは、ダミーのブックだけを置いた `~/workbook-intake-probe` を受取用フォルダにする（`dev/probe/settings/` の設定ファイルと、probe の MCP の定義の既定の値は、このフォルダを名指しする）。付録の `~/workbook-intake` はこのフォルダに読み替え、すべてのセッションを `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe'` を付けて起動する（引用符で `~` を残し、xlide・フック・`doctor.sh` が自分で展開する経路を通す）。probe のプラグインは検査なしで一部の読み取りを許し、項目 2 のプロジェクトの xlide にはフックがないので、本物の受取用フォルダを使うと、そこにあるブックも読めてしまう。

付録を写すときは、次も変える（2026-11-29、[KAD-45 の調査](../work/20261129_KAD-45_readme-accuracy/research-claude-code-docs.md#probe-settings)と[試験記録](../work/20261129_KAD-45_readme-accuracy/test-report.md#review)、[KAD-53 の調査](../work/20261129_KAD-53_strengthen-checks/research-claude-code-docs.md)）。

- probe は、確かめたコミットのきれいな複製から入れる: `D="$(mktemp -d)" && git clone -q --no-local <repo> "$D/repo" && git -C "$D/repo" checkout -q <確かめたコミットの完全な SHA>`。付録とこの節の `<repo>`（`marketplace add`、`--settings`、項目 2 で `.mcp.json` に写す元）は、すべて `$D/repo` に読み替える。作業ツリーのままだと、追跡していないファイルや、確かめた後に変わった中身が入るため（[版を上げる手順](#bump)のテストと同じ方針）。ローカルのディレクトリのマーケットプレイスは、写されずにその場所から動くので、複製は probe を外すまで残し、外した後に消す。
- 3 回目と 4 回目のセッション（項目 12〜14。deny の規則を比べる）は、ユーザー設定を外して起動する: `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude --setting-sources project,local --settings <repo>/dev/probe/settings/session-3a-read-deny.json`（4 回目は `session-3b-sandbox-deny.json`）。`--settings` のリストは、ユーザー設定のリストと合わさるので、ユーザー設定を外さないと、作者の deny や sandbox の設定が混ざる。`--scope local` で入れた probe の有効化は local にあるので残る。`--setting-sources project,local` では、`~/.claude.json` の user スコープの MCP のサーバー（作者の `playwright`）も `/mcp` から外れ、probe のプラグインの xlide は残る（2026-11-30、Claude Code 2.1.332。[KAD-53 の試験記録](../work/20261129_KAD-53_strengthen-checks/test-report.md#t3)）。
- 1 回目と 2 回目のセッションは、これまでどおり作者のユーザー設定のもとで起動する。下の比べる値は、そのもとで取ったもので、項目 4 の auto mode と、`${CLAUDE_PLUGIN_DATA}` の行の sandbox と `blockWritesOutsideWorkingDirectories` は、ユーザー設定から来ている。ユーザー設定の `env` に `WORKBOOK_INTAKE_DIR` があると、シェルで付けた `~/workbook-intake-probe` より優先される見込みがある（確かめていない。[KAD-53 の試験記録](../work/20261129_KAD-53_strengthen-checks/test-report.md#not-checked)）。そうなると、probe の xlide とフックのない項目 2 の xlide が、その値のフォルダを読む。そこで、どちらのセッションも、xlide を呼ぶ前に、ほかの Claude Code のセッションを閉じてから通常のターミナルで `pgrep -fl 'xlide-mcp.*--read-only'` を実行し、`--root` が `~/workbook-intake-probe`（またはその実体のパス）であることを見る。違えば、そのセッションを閉じて止める。
- 3a と 3b の設定ファイルは、ユーザー設定の代わりに、sandbox を有効にし（`failIfUnavailable: true` なので、始められなければ起動しない）、sandbox の外でのやり直しを止め、本物の受取用フォルダ `~/workbook-intake` の `denyRead` と `Read(...)` の deny を持つ。2 つが違うのは、ダミーのフォルダに置く規則（3a は `Read(...)` の deny、3b は `denyRead`）だけ。本物の受取用フォルダが別の場所なら、そのパスに書き換えた写しを使う。それでも、このセッションでは、ユーザー設定のほかの守り（秘密の場所の deny、uv の場所の拒否、自分のフック）は外れる。頼むのは付録のコマンドだけにし、ほかの確認は断る。
- managed settings は外せない。確かめる前に、`/status` の Status のタブの `Setting sources` の行を控える（[settings](https://code.claude.com/docs/en/settings.md) の "Confirm what loaded"）。`Enterprise managed settings` がなければ、policy のキーを届ける managed の源はない。あれば、括弧の中の届き方を控え、中身に sandbox・permissions・MCP・フックのキーがないことを確かめる。`(file)`・`(drop-ins)` は `/Library/Application Support/ClaudeCode/` の `managed-settings.json` と `managed-settings.d/` を読む。`(remote)` は手元の写しの `~/.claude/remote-settings.json` を読む（中身の形は確かめていない）。`(plist)` など、中身を手元で読む方法がドキュメントにないものは、管理者に確かめる（[managed-settings](https://code.claude.com/docs/en/managed-settings.md) の "Read the source in /status" と "Where each mechanism stores the policy"）。この行は、どのキーがどの源から来たかは示さない。`Skipped sources` の行があれば、それも控える。あわせて、`claude doctor` で捨てられた設定がないことと、`/Library/Application Support/ClaudeCode/managed-mcp.json` がないことを見る。キーがあれば、それと合わさった結果として控える。2026-11-30（2.1.332）の作者の環境では、`--setting-sources project,local` のセッションの行は `Setting sources:   Project local settings` だけで、`Skipped sources` の行はなかった。`claude doctor` は `Managed settings (remote): not fetched — requires an Enterprise or Team subscription` と `No installation issues found.` を出した。捨てられた設定があるときの `claude doctor` の出力は、確かめていない（[KAD-53 の試験記録](../work/20261129_KAD-53_strengthen-checks/test-report.md#t3)）。
- 作業用のディレクトリとその親のフォルダに、`.mcp.json` がないことを確かめる（項目 2 で写すときを除く）。Claude Code は親のフォルダの `.mcp.json` も読むので、同じコマンドの xlide があると、プラグインの xlide が外される。項目 2 で写すときを除き、各セッションを始めたら、`/mcp` に `plugin:workbook-intake:xlide` があり、ほかに xlide-mcp を同じコマンドで動かすサーバーがないことを見る。local スコープ（`~/.claude.json`）のそのようなサーバーは、名前によらず、`/mcp` で切っても、プラグインの xlide を外した（下の比べる値の表）。user スコープも同じになる見込みだが、試していない。あれば止めて、[README の「プロジェクトの xlide」](../../README.ja.md#project-xlide)のとおりに直す。
- Bash の結果は、モデルの言い換えを避けるため、コマンドの出力を作業用のディレクトリのファイルに書かせる（例: `ls ~/workbook-intake-probe > probe-3a-ls.txt 2>&1; echo "exit=$?" >> probe-3a-ls.txt`）。ファイル名はセッションとコマンドごとに分け、セッションを始める前に `rm -f` で消しておく。Claude には「1 回だけ実行し、拒否されても別のコマンドを試さない」と頼む。セッションを閉じた後に、通常のターミナルで読む。権限の判定で実行されなかったときはファイルができないので、そのときの Claude Code の文をそのまま控える。
- 始める前と終わった後に、本物のプラグインの記録（`jq '.plugins["workbook-intake@workbook-intake"]' ~/.claude/plugins/installed_plugins.json`）を控え、変わっていないことを確かめる。

比べる値（行の中に日付と版を書いていないものは、2026-11-25 に Claude Code 2.1.331 で確かめた値。書いてある行は、その行の手順で確かめる）:

| 項目 | 確かめた値 |
| --- | --- |
| サブエージェントから呼んだときの `agent_type` | `workbook-intake:excel-analyst`。`agent_id` も入る。メインの会話からの呼び出しには、どちらもない |
| AskUserQuestion の答え | PostToolUse の `tool_response.answers` に `{質問の文: 選んだラベル}` で入る。モデルが入力の `answers` に値を入れても、確認の画面が出て、人が選んだ答えに置き換わる |
| `additionalContext` の届き方 | PostToolUse（AskUserQuestion）が返した文が、次のモデルの呼び出しで読まれる |
| `onFailure: "block"` | 時間切れも終了コード 1 も、ツールの呼び出しを止める |
| `tool_input` | `{"file_path": "<絶対パス>"}` がそのまま入る。`mcp_server` は `{"name": "plugin:workbook-intake:xlide", "source": "plugin"}` |
| `session_id` | サブエージェントとメインの会話で同じ |
| `${WORKBOOK_INTAKE_DIR:-~/workbook-intake}` | 展開される（`xlide_doctor` の `workspace_roots` で見る）。probe の既定の値は `~/workbook-intake-probe`（2026-11-29 から）。変数を付けて起動すると既定の側は通らないが、引用符で `~` を残せば、xlide が `~` を展開することは確かめられる |
| プロジェクトの `.claude/settings.local.json` の `env` の `WORKBOOK_INTAKE_DIR` | ユーザー設定の `env` より優先され、Bash・フック・プロジェクトの `.mcp.json`・プラグインの MCP の定義に届く（2026-11-27、Claude Code 2.1.332。[kado-ta/dotfiles#161](https://github.com/kado-ta/dotfiles/pull/161) で確かめた。プラグインの定義がまだ `.mcp.json` だったときで、今の `mcp/xlide.json` は、2.1.332 の本体で同じ読み込みの処理を通る）。プラグインの定義への届き方は、ほかの Claude Code のセッションを閉じてから、通常のターミナルで `pgrep -fl 'xlide-mcp.*--read-only'` を実行し、`--root` で見る（ほかのセッションの xlide も出るため）。Bash への届き方は、スキルの最初の確かめで `doctor.sh` が出す `folder <パス>` の行で見る。README の「別の受取用フォルダを使う」が頼る |
| プロジェクトの同じコマンドの xlide | プラグインのものが重複として外される。`disabledMcpjsonServers: ["xlide"]` で戻る。2026-11-30（2.1.332）に、名前の違うサーバーで確かめ直した（[KAD-53 の試験記録](../work/20261129_KAD-53_strengthen-checks/test-report.md#t2)）。重複は名前によらない。project の `probe-xlide-copy2` は `disabledMcpjsonServers` で戻り、断ったサーバーは `/mcp` に出なくなった。local の `probe-xlide-copy`（`claude mcp add-json --scope local`）は、`/mcp` で切っても外れたままで、`claude mcp remove --scope local` で戻った。`remove` の後も、`~/.claude.json` のプロジェクトの `disabledMcpServers` に名前が残った。user スコープは試していない |
| プラグインの MCP の定義の場所 | Claude Code は、プロジェクトの `.mcp.json` を、起動したフォルダとすべての親のフォルダから読む。`.claude/settings.json` は、起動したフォルダからだけ読む（2026-11-29、2.1.332 の本体と [settings](https://code.claude.com/docs/en/settings.md) の "Where Claude Code keeps the local file in a git repository"）。そのため、リポジトリに `.mcp.json` を置かず（`tests/test_repository.py`）、プラグインの定義は `plugin.json` の `mcpServers` が指す `mcp/xlide.json` に置く。そこから読まれて `/mcp` に `plugin:workbook-intake:xlide`（65 ツール）が出ること、メインの会話からの `xlide_doctor` をフックが `wrong_caller` で拒否すること、`--root` が `WORKBOOK_INTAKE_DIR` の値に展開されることは、2026-11-29 に、空のフォルダで `claude --plugin-dir <リポジトリ>` を起動して確かめた（[試験記録](../work/20261128_dotfiles-pr161-followup/test-report.md#after-pr)）。リポジトリのルートと `hooks/` で起動したセッションの `/mcp` に `xlide` が出ないことも、同じ日に確かめた。移した後の最初の版の 0.1.2 では、定義が `.mcp.json` にあった前の版の 0.1.1 から `claude plugin update` で更新した後にも出ることを、作者が 2026-12-18 に Claude Code 2.1.351 で確かめた。確かめたのは、2026-11-30 に 0.1.1 から 0.1.2 に更新した、local スコープの 1 つのプロジェクトである。そのプロジェクトで起動した新しいセッションの `/mcp` では、Plugin MCPs の欄に `plugin:workbook-intake:xlide` が 65 ツールでつながり、名前が `xlide` だけのサーバーは出なかった。そのサーバーを選ぶと、`Plugin` の行は `workbook-intake` で、`Command` と `Config location` の行は出なかった。同じ版で、プラグイン以外のサーバーを選ぶと、`Command` と `Config location` の行は出た。Claude がそのプロジェクトの 0.1.2 のキャッシュを読むと、`.mcp.json` はなく、`mcp/xlide.json` だけがあった。user スコープでの更新と、複数のプロジェクトでの更新は確かめていない |
| 読み込みの拒否の settings | `sandbox.filesystem.denyRead` だけだと Read ツールは読める。`Read(...)` の deny だけだと Read ツールも Bash の `ls` も止まる。README は両方を必須にする。どちらでも xlide は読める。`test -d` は見える。2026-11-25 の値は `--settings` で足して確かめたもので、作者のユーザー設定と合わさっていた見込みがある。2026-11-29 に 2.1.332 で、ユーザー設定を外して、ダミーのフォルダへの `ls <フォルダ> > <ファイル>` を確かめ直した（[KAD-45 の試験記録](../work/20261129_KAD-45_readme-accuracy/test-report.md#ls-recheck)）。sandbox を有効にして `Read(...)` の deny だけを置いたとき（今の 3a）も、sandbox を無効にして `Read(...)` の deny だけを置いたときも、確認なしに権限の判定で拒否され、実行されなかった。sandbox を有効にして `denyRead` だけを置いたとき（今の 3b）は、`ls` は sandbox の中で動き、`ls: <フォルダ>: Operation not permitted` で失敗した（ファイルの中身は、セッションの中で Claude が読んで引用したもの）。両方をユーザー設定に置いたときは、リダイレクトのない `ls` を拒否したのは sandbox だった（同じ日、KAD-45 のコメント。違いの理由は確かめていない）。Read ツールと `test -d` は確かめ直していない |
| 拒否したフォルダの名前の変更・ハードリンク・symlink | sandbox は、`denyRead` のフォルダについて、`denyWrite` がなくても、フォルダの名前の変更、その親の名前の変更、中のファイルを外へ移すことを拒否する。中のファイルのハードリンクも作らせない（フォルダの親で起動したセッションからも、リポジトリのルートで起動したセッションからも）。symlink 越しに書いた規則は、Bash にも Read ツールにも実体の場所で効く（2026-11-28、Claude Code 2.1.332。手順は [research-path-escape.md](../work/20261128_dotfiles-pr161-followup/research-path-escape.md) の 1 回目と 2 回目）。どちらの回も、`--settings` で `allowUnsandboxedCommands: false` を渡した（sandbox が admin-required になる）条件で、作者のユーザー設定と合わせて試した。README の利用者のユーザー設定だけの構成でも同じかは確かめていない（拒否は Seatbelt で決まるので、同じ見込み）。出力は `claude -p` のモデルが書き写したもので、2 回目は片付けの前にフォルダの状態も確かめた。確かめ直すときは、probe.sh の出力を作業ディレクトリのファイルに書かせ（`bash probe.sh > out.txt 2>&1`）、通常のターミナルで読む。ドキュメントにあるのは symlink の扱いだけ。必須の設定の守りは、パスで当たる規則から外れられないことに頼る |
| `allowUnsandboxedCommands: false` | `dangerouslyDisableSandbox` 付きでも sandbox の中で動く（使った環境では、ふだんから無効だったため、この設定の効果とは言い切れない） |
| `${CLAUDE_PLUGIN_DATA}` | sandbox の Bash と Write ツールから書けない（dotfiles の環境） |
| ローカルのディレクトリのマーケットプレイス | プラグインはキャッシュに写されず、その場所から動く |
| `engines` | `{"claude-code": ">=2.1.295"}` を書いても validate は通り、読み込まれる |
| SHA で固定した `ref` を変えたとき | settings の宣言と登録の記録（`known_marketplaces.json`）が食い違うあいだ、マーケットプレイスは `claude plugin marketplace list` から消え、`marketplace update` は `Marketplace 'workbook-intake' not found`、`plugin update` は `Plugin "workbook-intake" not found` で失敗する。開いたままの対話のセッションの裏の処理が、宣言した `ref` に取り直す（すぐに閉じると取り直さない）。その後の `plugin update --scope local` で、そのプロジェクトの記録の `version`・`gitCommitSha`・`installPath` が新しい版になる（2026-11-28、Claude Code 2.1.332。手順は [research-plugin-update.md](../work/20261128_dotfiles-pr161-followup/research-plugin-update.md)）。README の「固定を新しいコミットに動かす」が頼る |

- [ ] 上の値と 1 つでも違えば、README の対象の記述と、フック・スキルの前提を見直す。違う項目は、使うのをやめて設計を見直す判断を、人に求める。
- [ ] スキルは、Claude Code がエージェントのチームが有効な間だけ Agent ツールに `name`・`team_name` の引数を足すことに頼る（2026-11-26、2.1.332 の本体で確かめた。`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` と `--agent-teams` を見る判定が偽のとき、スキーマから外す）。新しい版でも、チームを切ったセッションの Agent ツールにこれらの引数がなく、有効にしたセッションにはあることを確かめる。ほかの理由で現れる、またはチームが有効でも現れないなら、スキルの Step 0 の確かめを直す。
- [ ] スキルの Step 0 は、Read ツールが deny の規則を、バイナリの拡張子とファイルの有無より先に確かめることに頼る（2.1.332 の `validateInput` で、"File is in a directory that is denied by your permission settings." が "This tool cannot read binary files" より先）。`.xlsx` がバイナリの拡張子の一覧にあることにも頼る。新しい版でも、deny の規則がある受取用フォルダの存在しない `.xlsx` で前者が返り、規則がなければ後者が返ることを確かめる。順序が変わったら、スキルの Read の確かめを直す。
- [ ] `claude plugin validate . --strict` を通す。

<a name="records"></a>

## 保守の作業の記録

作業ごとに `docs/work/<ID>_<slug>/` を作る（ID は GitHub Issue なら `GH-<番号>`、なければ `YYYYMMDD_<slug>`）。更新した版、SkillSpector の結果の要点、許可リストの確かめ直しの結果、テストと実機の確認の結果を、`test-report.md` に書く。Claude Code の前提の確かめ直しは、`research-<topic>.md` に、確かめた値を書く。生成物（ログなど）は Git 管理外の `tmp/` に出す。
