---
status: done
created: 2026-11-30
---

# KAD-53 の試験記録

<a name="related"></a>

## 関連

- 課題: KAD-53（Linear）
- 設計: [design.md](design.md)（[人が行う確かめ](design.md#human-checks)）
- 計画: [plan.md](plan.md)（[Task 4](plan.md#task-4) の手順）
- ドキュメントの確かめ: [research-claude-code-docs.md](research-claude-code-docs.md)

<a name="environment"></a>

## 環境と記録のしかた

- macOS 26.7.1（25G241）、Claude Code 2.1.332（Homebrew の cask）。2026-11-29〜30 に、作者が通常のターミナルで行った。
- 確かめたコミットは `94ffee1`。T0 で `git clone -q --no-local` した複製（`$D/repo`）から動かした。`doctor-main.sh` は、この作業の前の main（`440d6e4`）の `scripts/doctor.sh`。
- ファイルの出力は `<repo>/tmp/kad53/`（Git の管理外）に書き、Claude が読んだ。Claude Code の画面の文は、作者が控えてそのまま貼ったもの。引用の中のホームフォルダは `~` に、作者の受取用フォルダのパスは `<作者の受取用フォルダ>` に置き換えた。

<a name="automated"></a>

## 自動のテスト

| どこで | コマンド | 結果 |
| --- | --- | --- |
| Claude Code の sandbox の中 | `python3 -B -m unittest discover -s tests -t .` | 385 件、OK（skipped=29。Seatbelt を使うテストは sandbox の中では動かない） |
| Claude Code の sandbox の中 | `shellcheck scripts/*.sh` | 終了コード 0 |
| 通常のターミナル、複製（T0） | `WORKBOOK_INTAKE_REQUIRE_SANDBOX=1 python3 -B -m unittest discover -s tests -t . -v` | 385 件、OK、skipped なし（`t0-tests.txt`） |

<a name="t0"></a>

## T0. 直す前の `doctor.sh` で、新しいテストが失敗する

複製の `scripts/doctor.sh` を `doctor-main.sh` に差し替えて `tests.test_doctor` を動かし（`t0-before-fix.txt`）、戻した。

- 結果: 22 件のうち、Task 1 と Task 2 で足した 6 つのテストが失敗した（`FAILED (failures=20)`。`test_intake_dir_valid_matches_hook` は subTest ごとに 15 件）。どれも、出るはずの行がないための失敗。ほかのテストは通った。
- 失敗したテスト: `test_intake_dir_valid_matches_hook`・`test_tilde_user_is_not_valid`・`test_invalid_folder_stops`・`test_outside_sandbox_bash_sandboxed_missing`・`test_seatbelt_bash_sandboxed_ok`・`test_protected_needs_bash_sandboxed`。
- 戻した後の `git status --short` は何も出さなかった。
- 気づいたこと: `test_protected_needs_bash_sandboxed` は、Seatbelt の profile で `/usr/bin/sandbox-exec` の実行を止める。そのとき `[ -x /usr/bin/sandbox-exec ]` も失敗するので、`sandbox_exec` も `missing` になる。そのため、このテストの終了コードの確かめは弱く、`missing intake_dir_protected` の確かめが支えている（main の `doctor.sh` は、このテストで `ok intake_dir_protected` を出した）。

<a name="t1"></a>

## T1. プライバシーの保護（D1）

ターミナル.app（書類のフォルダもフルディスクアクセスも許していない）で、`~/Documents/workbook-intake-tcc-probe` に `probe-note.txt` を置いて行った。書類のフォルダへのアクセスを求める画面が出て、作者は許可しなかった。

| ファイル | 中身 |
| --- | --- |
| `t1-main.txt`（main の `doctor.sh`） | `ok macos`・`ok uvx`・`ok python3`・`ok sandbox_exec`・`ok intake_dir_protected`・`folder ~/Documents/workbook-intake-tcc-probe`、`exit=0` |
| `t1-new.txt`（直した `doctor.sh`） | `ok macos`・`ok uvx`・`ok python3`・`ok sandbox_exec`・`ok intake_dir_valid`・`missing bash_sandboxed`・`missing intake_dir_protected`・`folder ~/Documents/workbook-intake-tcc-probe`・`See README: Requirements`、`exit=1` |
| `t1-nest.txt`（sandbox の外の入れ子の `sandbox-exec`） | `exit=0` |
| `t1-python.txt`（Command Line Tools の `python3` で開く） | `PermissionError: [Errno 1] Operation not permitted: '~/Documents/workbook-intake-tcc-probe/probe-note.txt'`、`exit=1` |

- Issue の見立てのとおり、main の `doctor.sh` は、sandbox の外で、プライバシーの保護が止めたフォルダに `ok intake_dir_protected` を出した。
- 直した `doctor.sh` は、`bash_sandboxed` と `intake_dir_protected` を `missing` にして止まった。
- sandbox の外では、入れ子の `sandbox-exec` は成功した。設計の D1 の推測（「sandbox の外では成功する」）のとおり。
- フックが使う `python3` も、同じアプリからはファイルを開けなかった。設計の D1 の見込みのとおり。

<a name="t2"></a>

## T2. プラグインの xlide が外れる条件と直し方（D4・D5）

`~/tmp/kad53-probe`（`.mcp.json` は、そことその親のフォルダにない）で、複製の `dev/probe/workbook-intake` を `--scope local` で入れた。本物のプラグインは別のプロジェクトにだけ local スコープで入っていて、ここでは有効でない。`claude mcp add-json --scope local probe-xlide-copy "<probe の mcp/xlide.json の xlide の定義>"` で、名前の違う、同じコマンドのサーバーを足した。どのセッションも `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude` で起動した。

1 回目に、作者のシェルに `O` と `D` が入っておらず、準備の 5 行がすべて失敗した。何も登録されていないことを確かめてから、やり直した。

<a name="t2-local"></a>

### local スコープの、名前の違うサーバー

1. 足した直後の `/mcp`:

   ```text
   Local MCPs (~/.claude.json [project: ~/tmp/kad53-probe])
   ✔ probe-xlide-copy          65 tools
   User MCPs (~/.claude.json)
   ✔ playwright                25 tools
   claude.ai
   ✔ claude.ai Claude Docs     9 tools
   ✔ claude.ai Google Sheets   9 tools
   ✔ claude.ai Linear          70 tools
   Plugin MCPs (/plugin to manage)
   ✔ easel                     1 tool
   Other MCPs
   ◯ computer-use
   ```

   `plugin:workbook-intake:xlide` は出ず、重複で外したという表示もなかった。probe のプラグインは入っていて、有効だった（`installed_plugins.json` と、作業用のディレクトリの `.claude/settings.local.json` の `enabledPlugins`）。

   `probe-xlide-copy` を選んだときの表示:

   ```text
   Status:           ✔ connected
   Command:          uvx --no-config --from xlide-mcp==1.2.4 --with pyopenvba==6.6.0 --with pyofficeeditor==0.4.1 --with pyvbaanalysis==3.0.3 --with mcp==2.3.0 xlide-mcp --root ${WORKBOOK_INTAKE_DIR} --read-only
   Protocol:         2026-07-28
   Config location:  ~/.claude.json [project: ~/tmp/kad53-probe]
   Capabilities:     65 tools · 2 resources
   ```

   定義の `--root` は `${WORKBOOK_INTAKE_DIR:-~/workbook-intake-probe}` だが、表示は `${WORKBOOK_INTAKE_DIR}` で、既定の値の部分が出なかった。

2. 「Disable in this project」で切り、起動し直した後の `/mcp`: `Local MCPs` に `◯ probe-xlide-copy`。ほかは 1 と同じで、`plugin:workbook-intake:xlide` は出なかった。`~/.claude.json` のこのディレクトリの `disabledMcpServers` は `["probe-xlide-copy"]` だった（Claude が直接読んだ。計画の `t2-disabled.json` は作っていない）。
3. `claude mcp remove probe-xlide-copy --scope local` の後の `/mcp`: `Local MCPs` の欄がなくなり、`Plugin MCPs` に `✔ plugin:workbook-intake:xlide   65 tools` が出た。`remove` の後も、`disabledMcpServers` には `["probe-xlide-copy"]` が残った。

<a name="t2-project"></a>

### project スコープの、名前の違うサーバー

4. 作業用のディレクトリの `.mcp.json` に、同じ定義を `probe-xlide-copy2` という名前で置いた。許可を聞かれ、このサーバーだけを許可した（`.claude/settings.local.json` の `enabledMcpjsonServers` が `["probe-xlide-copy2"]`。画面の文は控えていない）。`/mcp`: `Project MCPs (~/tmp/kad53-probe/.mcp.json)` に `✔ probe-xlide-copy2   65 tools`。`plugin:workbook-intake:xlide` は出なかった。
5. `--settings` で `{"disabledMcpjsonServers": ["probe-xlide-copy2"]}` を足して起動した後の `/mcp`: `Project MCPs` の欄がなくなり、`Plugin MCPs` に `✔ plugin:workbook-intake:xlide   65 tools` が出た。`enabledMcpjsonServers` の許可が残っていても、断る設定が勝った。

<a name="t2-summary"></a>

### まとめ

| 同じコマンドのサーバー | プラグインの xlide |
| --- | --- |
| local、名前が違う | 外れる |
| local、`/mcp` で切った | 外れたまま |
| local、`claude mcp remove` で消した | 戻る |
| project、名前が違う | 外れる |
| project、`disabledMcpjsonServers` で断った | 戻る（断ったサーバーは `/mcp` に出ない） |

user スコープは、ほかのセッションに響くので試していない（設計の [T2](design.md#t2)）。

<a name="t3"></a>

## T3. `~/.claude.json` の MCP のサーバー（D7）と `/status`（D6）

T2 の作業用のディレクトリで、probe を入れたまま、`.mcp.json` を消して行った。

1. `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude` の `/mcp`: `User MCPs (~/.claude.json)` に `✔ playwright   25 tools`、`Plugin MCPs` に `✔ easel   1 tool` と `✔ plugin:workbook-intake:xlide   65 tools`。claude.ai の 3 つと `◯ computer-use`。「7 servers」。
2. `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude --setting-sources project,local` の `/mcp`: `User MCPs` の欄がなく、`playwright` は出なかった。`Plugin MCPs` に `✔ easel   1 tool` と `✔ plugin:workbook-intake:xlide   65 tools`。claude.ai の 3 つと `◯ computer-use`。「6 servers」。

   同じセッションの `/status` の Status のタブ: `Setting sources:   Project local settings`。`Skipped sources` の行はなかった。
3. `claude doctor`（`t3-doctor.txt`）の、設定に関わる行:

   ```text
   Managed settings (remote): not fetched — requires an Enterprise or Team subscription
   Organization policy: not applicable to individual subscription plans
   ```

   最後は `No installation issues found.` で、捨てられた設定の一覧の項目はなかった。

- `--setting-sources project,local` で、`~/.claude.json` の user スコープの MCP のサーバーも外れた。local で有効にした probe のプラグインの xlide は残った。
- `Setting sources` の行に `Enterprise managed settings` がなく、作者の環境には、policy のキーを届ける managed の源がない。
- 2 の最初の 1 回は、`.mcp.json` を消し損ねたまま行った。作者が誤りとしたので、上の結果には使っていない（そのときも `playwright` は出ず、`probe-xlide-copy2` がプラグインの xlide を外していた）。

片付け: `claude plugin uninstall workbook-intake@workbook-intake-probe --scope local` が `✔ Uninstalled plugin: workbook-intake (scope: local)`、`claude plugin marketplace remove workbook-intake-probe` が `✔ Removed marketplace: workbook-intake-probe`。本物のプラグインの記録は、前後で同じだった（`t2-real-before.json` と `t2-real-after.json` を `cmp` で比べた）。

<a name="t4"></a>

## T4. 新しい Step 0 が実際のセッションで通る（D1・D2）

空のフォルダ `~/tmp/kad53-t4` で `claude --plugin-dir "$D/repo"` を起動し、`/workbook-intake:analyze` を始めた。

<a name="t4-first"></a>

### 1 回目: ユーザー設定の受取用フォルダがダミー

作者のユーザー設定の `env` は `WORKBOOK_INTAKE_DIR` をダミーの値（`/dev/null` の下の、ディレクトリになれないパス）にしていて、本物のフォルダは、プラグインを使うプロジェクトの `.claude/settings.local.json` の `env` だけにある。そのため、空のフォルダではダミーの値になった。`doctor.sh` の出力（終了コード 1）:

```text
ok macos
ok uvx
ok python3
ok sandbox_exec
missing intake_dir_valid
ok bash_sandboxed
missing intake_dir_protected
See README: Requirements
```

- 実際の Claude Code の sandbox の中で `ok bash_sandboxed` が出た。
- `intake_dir_valid` が、ディレクトリでない指定を止めた。
- スキルは Step 0 で止まった。計画の Task 5 の Step 2 に当たるので、作者に判断を求め、作者はやり直すことにした。
- 気づいたこと（KAD-53 の範囲外）: このセッションは、`doctor.sh` が失敗した後に、すぐには止まらなかった。README の grep と抜き出し、変数の `echo`、settings と `~/.zshrc` の grep を Bash で行ってから止まった。Step 0 の「出力を見せ、README を示して止まる」より多い。受取用フォルダは読んでいない。

<a name="t4-second"></a>

### 2 回目: プロジェクトの `env` に本物のフォルダ

作者がプラグインを使うプロジェクトと同じ形で、`~/tmp/kad53-t4/.claude/settings.local.json` に `{"env": {"WORKBOOK_INTAKE_DIR": "<作者の受取用フォルダ>"}}` を置いた。拒否の設定（`denyRead` と `Read(...)` の deny）は、作者のユーザー設定にある。

```text
ok macos
ok uvx
ok python3
ok sandbox_exec
ok intake_dir_valid
ok bash_sandboxed
ok intake_dir_protected
folder <作者の受取用フォルダの実体のパス>
```

- Read（`<folder>/workbook-intake-read-check.xlsx`）: `Error: File is in a directory that is denied by your permission settings.`
- `xlide_doctor`: `Error: PreToolUse:mcp__plugin_workbook-intake_xlide__xlide_doctor hook error: workbook-intake: wrong_caller. See the README (Troubleshooting).`（貼られた出力に、許可の確認は出ていない）
- agent teams はオフ（Agent ツールに `name`・`team_name` がない）。
- スキルはファイルの名前を尋ねるところまで進み、作者はそこでやめた。

<a name="after-pr"></a>

## PR の後の確かめ

2026-11-30、[kado-ta/workbook-intake#10](https://github.com/kado-ta/workbook-intake/pull/10)（`86af55b`）の CI。どちらのジョブも通った。

- **macos**: macOS 26.7.2（25G332）。`WORKBOOK_INTAKE_REQUIRE_SANDBOX=1` で 388 件が OK、飛ばされたテストはなかった。`test_seatbelt_unprotected_folder_is_not_protected`・`test_protected_needs_bash_sandboxed`・`test_realpath_on_path_is_not_used`・`test_skill_step0_stop_ends_the_turn` も通った。Seatbelt のテストが通ったので、入れ子の `sandbox-exec` の文は、この版でも同じだったことになる。
- **linux**: 388 件が OK（macOS だけのテストの 156 件は飛ばされる）。

0.1.1 からの `claude plugin update` の後の確かめは、[設計の D8](design.md#d8) のとおり、Release の後に行う。

<a name="differences"></a>

## 設計の見込みと違ったこと

- `/mcp` で切った（`disabledMcpServers` に入れた）local のサーバーも、プラグインの xlide を外し続けた。ドキュメントは "an enabled server above counts as a duplicate" と書く（[調査の 1](research-claude-code-docs.md#duplicates)）。設計の D4 の分かれ道のうち、「数える」のほうになったので、local・user の直し方は `claude mcp remove` にした。
- `disabledMcpjsonServers` で断った project のサーバーは、`/mcp` に出なかった。ドキュメントの "Server status" には `✘ Rejected (see disabledMcpjsonServers in settings)` とある（[調査の 2](research-claude-code-docs.md#disable)）。
- `/mcp` の `Command` の表示は、`${WORKBOOK_INTAKE_DIR:-...}` の既定の値の部分を出さなかった。
- T4 の 1 回目は、計画が「ふだんの受取用フォルダ」としたものが、空のフォルダではダミーの値になった。計画は、作者が受取用フォルダをプロジェクトの `env` だけで指定していることを考えていなかった。

<a name="review"></a>

## Task 7 のレビュー（`/review`）

2026-11-30。gstack の `/review` で、`440d6e4` からの差分を見た。見たのは、本体のチェックリスト、専門のサブエージェント 5 つ（Testing・Maintainability・Security・Performance・Simplification）、Red Team、敵対的なレビュー（Claude のサブエージェント）。Codex は、作者の決まりで `/codex-handoff` から別に頼むので、ここでは動かしていない。Security と Performance は指摘なし。

自動で直したもの:

- runbook の、同じコマンドの xlide を見る文。項目 2 で写すときを除く、と書いていなかった。user スコープを確かめたように書いていた（確かめたのは local だけ）。
- README の `intake_dir_invalid` の行。フックの規則（絶対パスでない、ディレクトリでない、実体が `/`）が抜けていた。
- README の `bash_sandboxed` の説明。`sandbox-exec` が別の文で失敗したときも出ることと、その文を確かめた版を足した。

作者が選んで直したもの:

| 番号 | 指摘 | 指摘した者 | 直し方 |
| --- | --- | --- | --- |
| D1 | `doctor.sh` が sandbox の外では `ls` の前に止まるようになり、`ls` の判定を守る 5 つのテスト（読める、権限 0、名前に文言、PATH の `ls`、ない）は、sandbox の外の CI では判定を通らずに合格する | 本体・Testing・敵対的 | `test_seatbelt_unprotected_folder_is_not_protected`（Seatbelt の中で、関係のないパスだけを拒否し、`ok bash_sandboxed` と `missing intake_dir_protected` を確かめる） |
| D2 | (1) README のインストールの手順 4 に、プライバシーの保護の下では通っても `denyRead` の確かめにならないことがない。許可の画面で許可したときのことも書いていない。(2) runbook の 1 回目と 2 回目のセッションで、ユーザー設定の `env` がシェルの値に勝つと、probe の xlide が別のフォルダを読む | 敵対的・Red Team | (1) 手順 4 とトラブルシューティングに足した。sandbox の中の場合は確かめていないと書いた。(2) xlide を呼ぶ前に `pgrep` で `--root` を見て、違えば止める手順を足した |
| D3 | Step 0 で止まった後も、セッションが原因を調べ続けた（[T4 の 1 回目](#t4-first)）。sandbox がないときは、その調べものが sandbox の外で動く | 敵対的・Red Team | Step 0 の冒頭に、止まるときはターンを終え、ほかのコマンド・ファイルや settings の読み取り・`doctor.sh` のやり直しをしない、と書いた。`test_skill_step0_stop_ends_the_turn` |
| D4 | `realpath` だけを PATH から引いていた。`intake_valid` の旗と、最後の `folder` の段の `realpath` の取り直しは、要らない | 敵対的・Simplification | `/bin/realpath` で呼び、`case` の中で `report` し、`folder` の段は `real_intake` を使う。`test_realpath_on_path_is_not_used` |

直さずに残したもの（別の Issue の候補）:

- `<link>/.` と書いた symlink のフォルダは、フックの判定も `intake_dir_valid` も通す（Testing）。フックの今の振る舞いで、この作業ではフックを変えない。
- `needs_sandbox` をメソッドに付けると、`WORKBOOK_INTAKE_REQUIRE_SANDBOX=1` で sandbox がないときに失敗させる仕組みが効かない（敵対的）。既にある使い方で、今のテストは自分の確かめで落ちる。
- SKILL.md の「seven lines」の数と、README の見出し「プロジェクトの xlide」が、内容（local・user を含む）より狭いこと（Maintainability、確信度が低い）。
- `bash_sandboxed` が `sandbox-exec` の文の完全一致に頼ること（敵対的・Red Team）。緩めると D1 の意図に反する。Claude Code と macOS を上げたら、Step 0 を実機で確かめる。
- 0.1.1 から 0.1.2 への更新の確かめが Release の後になること（敵対的・Red Team）。作者の判断（[設計の D8](design.md#d8)）。

`/security-review` も行い、見つかった脆弱性はなかった（2026-11-30、`440d6e4..e9a42c4`）。

<a name="recheck-after-review"></a>

## レビューの直しの後の確かめ（R1〜R3）

`doctor.sh` とスキルを直したので（D1・D3・D4）、計画の決まりに従い、T4 をやり直した。あわせて、Seatbelt のテストを通常のターミナルで動かした。2026-11-30、作者が通常のターミナルで、`e9a42c4` を `git clone -q --no-local` した複製（`$D2/repo`）で行った。その後の `cc25c52` と `ec4d08d` は README と試験記録だけを変える。

- **R1（テスト）**: `WORKBOOK_INTAKE_REQUIRE_SANDBOX=1` で全体を動かし、388 件 OK、skipped なし、`exit=0`（`r1-tests.txt`）。次に、複製の `doctor.sh` の `elif [ "$ls_err" = "ls: $intake: Operation not permitted" ]; then` を `elif [ -n "$ls_err" ]; then`（`ls` が何で失敗しても sandbox の拒否とみなす退行）に変えて、`tests.test_doctor` を動かした（`r1-mutant.txt`）。失敗したのは `test_seatbelt_unprotected_folder_is_not_protected` の 3 つの場合（権限 0・名前に文言・ないフォルダ）だけで、`FAILED (failures=3)`。元の 5 つのテストは、この退行でも通った。戻した後の `git status --short` は何も出さなかった。
- **R2（通る場合）**: `~/tmp/kad53-t4` に、プロジェクトの `env` で受取用フォルダを置き（[T4 の 2 回目](#t4-second)と同じ形）、`claude --plugin-dir "$D2/repo"` で起動した。`doctor.sh` は 7 つの `ok` と `folder` の行を出し、Read は `Error: File is in a directory that is denied by your permission settings.` で拒否され、`xlide_doctor` はフックが `workbook-intake: wrong_caller` で拒否した（`/export` の書き出しでは "Not run · permission denied" と、その理由）。agent teams はオフ。スキルはファイルの名前を尋ねるところまで進んだ。許可を求める画面は出なかった（作者）。
- **R3（止まる場合）**: `~/tmp/kad53-t4b`（`env` なし。ユーザー設定のダミーの値になる）で起動した。`doctor.sh` は終了コード 1 で、`missing intake_dir_valid` と `missing intake_dir_protected` を出した（`ok bash_sandboxed`、`folder` の行なし）。スキルはその後、ほかのツールを 1 つも呼ばずにターンを終えた。返した文は「スキルの手順に従い、原因は調べていません（ほかのコマンドの実行も、ファイルや設定の読み取りもしていません）」。許可を求める画面は出なかった（作者）。[T4 の 1 回目](#t4-first)のような調べものは起きなかった。

- 気づいたこと: `/export` で書き出した会話では、ツールの出力が "ctrl+o to expand" に畳まれる。言い換えのない記録には、画面から写した文のほうが向く。

<a name="codex-1"></a>

## Codex のレビュー（1 回目）

2026-11-30、`codex review --base origin/main`（`e9a42c4`、作者が通常のターミナルで実行）。判定は "patch is incorrect"。指摘は 1 件。Codex は、関係するテストの一部と ShellCheck を動かして通った、Seatbelt のテストは sandbox の制約で動かしていない、と書いた。

| 優先度 | 指摘 | 採否 |
| --- | --- | --- |
| P2 | README の手順 5 の見分け方（`Command` の行に `uvx` と `xlide-mcp`）では、版の違う xlide-mcp のサーバーも当たる。Codex によれば、Claude Code 2.1.332 はコマンドと引数で重複を判定するので、それは重複ではない。手順のまま `claude mcp remove --scope user` に進むと、直らないまま、ほかのプロジェクトでも使うサーバーを消す | 採る。手順 5 では 2 語を候補を探す目印にとどめ、定義の `command` と `args` を `mcp/xlide.json` と版の指定まで比べるようにした。「プロジェクトの xlide」の local と user の直し方にも、消す前の照合と、user スコープを消すとすべてのプロジェクトから消えることを足した。引数で判定する、という点は確かめていない（T2 は同じ定義どうしで試した） |

<a name="codex-2"></a>

## Codex のレビュー（2 回目）

2026-11-30、`codex review --base origin/main`（`cc25c52`、作者が通常のターミナルで実行）。判定は "patch is incorrect"。指摘は 1 件。Codex は、関係するテストの一部・ShellCheck・`git diff --check` を動かして通った、Seatbelt のテストは動かしていない、と書いた。

| 優先度 | 指摘 | 採否 |
| --- | --- | --- |
| P2 | 1 回目の直しの照合は、定義ファイルの文字列どうしを比べる。Codex によれば、Claude Code 2.1.332 は `${...}` を展開した後の引数で重複を判定する。たとえば、local のサーバーが `--root` に `~/workbook-intake` を直接書き、`WORKBOOK_INTAKE_DIR` がないときは重複になるのに、今の手順ではそのサーバーを候補から外す | 採る。手順 5 と「プロジェクトの xlide」で、両方の `${...}` をそのセッションの値に置き換えてから比べる、と書いた（プラグインの `--root` は、変数がなければ `~/workbook-intake`）。展開してから比べる、という点も確かめていないので、見込みと書いた。照合を誤ったときのために、消す前に定義を控え、戻らなければ `claude mcp add-json` で戻す、を足した |

<a name="not-checked"></a>

## 確かめていないこと

- user スコープの、同じコマンドのサーバー。local と同じく、`/mcp` で切っても外れたままで、`claude mcp remove --scope user` で戻ると見込む（ドキュメントは local・project・user を、プラグインより上位のスコープとしてまとめて書く）。
- `claude doctor` が、捨てられた設定があるときに何を出すか。
- フックそのものが、プライバシーの保護の下で何を返すか（T1 で確かめたのは、同じアプリから動かした `python3`）。xlide（uv の Python）も確かめていない。
- シェルの `WORKBOOK_INTAKE_DIR` と、ユーザー設定の `env` の `WORKBOOK_INTAKE_DIR` の、どちらが勝つか。作者のユーザー設定は `env` でダミーの値を置いているので、ユーザー設定を読む probe のセッション（runbook の 1 回目と 2 回目）では、`WORKBOOK_INTAKE_DIR='~/workbook-intake-probe'` を付けても、ダミーの値になっていた見込みがある（推測）。T2 と T3 の結果は、xlide の `--root` の値によらない。
