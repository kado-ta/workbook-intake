---
status: in-progress
created: 2026-11-29
---

# スキルの最初の確かめと、保守の確かめ直しの手順を強める計画（KAD-53）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**目的:** `doctor.sh` に `intake_dir_valid` と `bash_sandboxed` を足して Step 0 で止める場合を増やし、README と runbook の 4 項目を、確かめた事実で直す。

**作り:** `doctor.sh` は、フックと同じフォルダの規則と、入れ子の `sandbox-exec` が失敗するかを見る。スキルは 7 つの `ok` の行を求める。文書の項目は、ドキュメントの調査と、人が 1 回にまとめて行う確かめ（T0〜T4）の結果で書く。

**使うもの:** Bash（`scripts/doctor.sh`）、Python 3.9 の `unittest`、shellcheck、Claude Code 2.1.332。

**設計:** [design.md](design.md)

**実行のしかた:** このセッションで私が実装する（Native）。タスクが `doctor.sh` と README の同じ箇所を順に変え、途中に人の確かめが入るため。最後に `/review` などのレビューを行う（[レビューと PR](#task-7)）。

<a name="related"></a>

## 関連

- 課題: KAD-53（Linear）
- 設計: [design.md](design.md)
- 調査: [research-claude-code-docs.md](research-claude-code-docs.md)（Task 3 で作る）
- 試験記録: [test-report.md](test-report.md)（Task 4 で作る）

<a name="constraints"></a>

## 全体の制約

- `hooks/` は変えない。どの変更も、止まる場合を足すだけにする。
- `doctor.sh` の新しい項目は、既にある項目と同じく、`report <項目> 0` と `report <項目> 1` を文字どおりに書く（テストがこの形で項目を集める）。
- `doctor.sh` のコマンドは絶対パスで呼び、比べる出力は `LC_ALL=C` で取る。`shellcheck scripts/*.sh` が通ること（CI の linux のジョブ）。
- `doctor.sh` の項目の順: `macos`・`uvx`・`python3`・`sandbox_exec`・`intake_dir_valid`・`bash_sandboxed`・`intake_dir_protected`。その後に `folder <パス>`。
- README は日英を同じコミットで、同じ内容に直す。
- コミットメッセージは英語（AGENTS.md）。本文の最後に `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` を付ける。
- 人に頼む手順には、リポジトリの絶対パスを書かず `<repo>` と書く（公開のリポジトリに作者の環境を書かないため）。
- テストの実行（sandbox の中。Seatbelt のテストは飛ばされる）: `python3 -B -m unittest discover -s tests -t .`

<a name="review-focus"></a>

## レビューで見ること

テストで押さえにくく、利用者に響きやすい順:

1. `/usr/bin/sandbox-exec` がないとき: `missing sandbox_exec` と `missing bash_sandboxed` の両方が出て止まる。テストでは作れない（絶対パス）。コードを読んで確かめる。
2. `WORKBOOK_INTAKE_DIR='~root/x'` のような `~user` の形: `doctor.sh` は絶対パスでないとして `missing intake_dir_valid` を出す（フックは展開する。止まる側のずれ）。Task 1 のテストで押さえる。
3. 親のフォルダが symlink で、受取用フォルダ自体は symlink でない: フックは通すので、`doctor.sh` も `ok intake_dir_valid` を出す。Task 1 のテストで押さえる。
4. `sandbox-exec` が別の文で失敗する（実行が拒否されるなど）: `missing bash_sandboxed` と `missing intake_dir_protected`。Task 2 のテストで押さえる。
5. 名前に空白のある受取用フォルダ: 既存のテストに加え、Task 1 のテストの値に入れる。

---

<a name="task-0"></a>

## Task 0. 設計と計画をコミットする

計画の承認の後に行う。`design.md` と `plan.md` の `status` を `in-progress` にする。

```bash
git add docs/work/20261129_KAD-53_strengthen-checks/design.md docs/work/20261129_KAD-53_strengthen-checks/plan.md
git commit -m "docs: add the design and the plan for KAD-53"
```

<a name="task-1"></a>

## Task 1. `intake_dir_valid`（D2）

**変えるファイル:**

- `scripts/doctor.sh`（`intake` を決めた後、`intake_dir_protected` の判定の前）
- `skills/analyze/SKILL.md`（Step 0 の最初の段落）
- `README.ja.md`・`README.md`（`doctor.sh` の項目を並べる 2 か所: 必要なものの節と、トラブルシューティングの「`doctor.sh` の項目」）
- `tests/test_doctor.py`・`tests/test_readme.py`・`tests/test_skill_and_agent.py`

**受け渡し:**

- 使うもの: `hooks/intake_common.py` の `resolve_in_intake(path) -> (realpath | None, reason)`。フォルダが使えないとき `reason == "intake_dir_invalid"`。
- 作るもの: `doctor.sh` の行 `ok intake_dir_valid` / `missing intake_dir_valid`。

- [ ] **Step 1: 失敗するテストを書く**

`tests/test_doctor.py` の `DoctorTest` に足す。

- `test_intake_dir_valid_matches_hook`: 次の値ごとに、`HOME=self.home` と `WORKBOOK_INTAKE_DIR=<値>` で `doctor.sh` を動かす。同じ `HOME`・`WORKBOOK_INTAKE_DIR` を `os.environ` に当てたうえで（終わったら戻す）、`intake_common.resolve_in_intake("/nonexistent-kad53/x.xlsx")` を呼ぶ。`intake_common` は `importlib` でファイルから読み込む。`reason == "intake_dir_invalid"` なら `"missing intake_dir_valid"` が、そうでなければ `"ok intake_dir_valid"` が、`stdout.splitlines()` にあることを確かめる（`subTest` で値ごとに）。
  - 通る値: `""`、`str(self.intake)`、`"~/workbook-intake"`、`str(self.intake) + "/"`、`str(self.home / "tilde dir")`（作る）、`str(self.home / "via-link" / "sub")`（`via-link` は `real-parent` への symlink、`real-parent/sub` は実際のディレクトリ）
  - 止まる値: `"relative/dir"`、`"/"`、`"//"`、`"/."`、`str(self.home / "a:b")`（作る）、`str(self.home / "link")`（`self.intake` への symlink）、`str(self.home / "link") + "/"`、`str(self.home / "missing")`、`str(self.home / "file")`（通常のファイル）
- `test_tilde_user_is_not_valid`: `WORKBOOK_INTAKE_DIR="~root/x"` で `"missing intake_dir_valid"` が出る（フックとは比べない）。
- `test_invalid_folder_stops`: `WORKBOOK_INTAKE_DIR=str(self.home / "link")`（symlink）で、終了コードが 1、`"See README: Requirements"` が出る。

`tests/test_readme.py` の `test_vocabulary_is_documented_in_both` の項目の集め方を、`re.findall(r"\breport (\w+) [01]\b", doctor)` の重複を除いたものに変える（今の 2 つの `re.findall` を置き換える）。

`tests/test_skill_and_agent.py` に `test_skill_requires_every_doctor_item` を足す。`doctor.sh` から同じ正規表現で項目を集め、`test_skill_requires_protected_folder_before_step1` と同じく `Stop` で始まり `` `ok intake_dir_protected` `` を含む段落を探し、その段落の `` re.findall(r"`ok (\w+)`", ...) `` の集合が、`doctor.sh` の項目の集合と等しいことを確かめる。

- [ ] **Step 2: 失敗することを確かめる**

実行: `python3 -B -m unittest tests.test_doctor tests.test_readme tests.test_skill_and_agent`
期待: `test_intake_dir_valid_matches_hook`・`test_tilde_user_is_not_valid`・`test_invalid_folder_stops` が、`intake_dir_valid` の行がないので失敗する。README とスキルのテストは、まだ項目がないので通る。

- [ ] **Step 3: `doctor.sh` に `intake_dir_valid` を足す**

規則は `resolve_in_intake()` のフォルダの判定と同じ。`intake` が `:` を含む、`/` で始まらない、`/` そのもの、symlink（`-L`）、ディレクトリでない（`-d` でない）、`realpath` が失敗するか `/` を返す、のどれかなら `report intake_dir_valid 1`、ほかは `report intake_dir_valid 0`。コメントに、`resolve_in_intake()` と同じ規則であること、`~user` の形はフックだけが展開するので、ここでは絶対パスでないとして止めることを書く。

- [ ] **Step 4: テストが通ることを確かめ、README とスキルのテストが失敗することを確かめる**

実行: `python3 -B -m unittest tests.test_doctor tests.test_readme tests.test_skill_and_agent`
期待: `test_doctor` の 3 つは通る。`test_vocabulary_is_documented_in_both`（README に `intake_dir_valid` がない）と `test_skill_requires_every_doctor_item`（スキルにない）が失敗する。

- [ ] **Step 5: スキルと README を直す**

- `SKILL.md` の Step 0: 「does not print all five lines ...」を「does not print all six lines `ok macos`, `ok uvx`, `ok python3`, `ok sandbox_exec`, `ok intake_dir_valid` and `ok intake_dir_protected`」にする（Task 2 で 7 つにする）。
- README（日英）の項目の並び 2 か所に `intake_dir_valid` を足す。トラブルシューティングの説明: `intake_dir_valid`（受取用フォルダの指定を、フックが使えない: 絶対パスでない、`/` そのもの、`:` を含む、symlink、ディレクトリでない、実体が `/`。`~user` の形は使えない）。英語も同じ内容。

- [ ] **Step 6: すべて通ることを確かめる**

実行: `python3 -B -m unittest discover -s tests -t .` と `shellcheck scripts/*.sh`
期待: どちらも失敗なし。

- [ ] **Step 7: コミットする**

```bash
git add scripts/doctor.sh skills/analyze/SKILL.md README.md README.ja.md tests/test_doctor.py tests/test_readme.py tests/test_skill_and_agent.py
git commit -m "feat: stop at the skill's first check on an intake folder the hook rejects"
```

本文: フックの `intake_dir_invalid` と同じ規則を `doctor.sh` で当てること、`~user` の違い。

<a name="task-2"></a>

## Task 2. `bash_sandboxed`（D1）

**変えるファイル:** `scripts/doctor.sh`、`skills/analyze/SKILL.md`、`README.ja.md`・`README.md`（Task 1 と同じ 2 か所）、`tests/test_doctor.py`

**受け渡し:**

- 使うもの: Task 1 の項目の並びと、`test_skill_requires_every_doctor_item`。
- 作るもの: `doctor.sh` の行 `ok bash_sandboxed` / `missing bash_sandboxed`。`intake_dir_protected` は、`bash_sandboxed` が `ok` のときだけ `ok`。

- [ ] **Step 1: 失敗するテストを書く**

`tests/test_doctor.py` の `DoctorTest`。`_run_in_seatbelt(denied, **extra)` に、プロファイルの末尾に足す規則の引数 `extra_rules=""` を足す。

- `test_outside_sandbox_bash_sandboxed_missing`（`@needs_sandbox`。Seatbelt の外でしか動かないため）: `self._fake_uvx()` の後、`run_doctor()` の `stdout.splitlines()` に `"missing bash_sandboxed"` がある。
- `test_seatbelt_bash_sandboxed_ok`（`@needs_sandbox`）: `_run_in_seatbelt(self.intake)` の行に `"ok bash_sandboxed"` がある。
- `test_protected_needs_bash_sandboxed`（`@needs_sandbox`）: `_run_in_seatbelt(self.intake, extra_rules='(deny process-exec (literal "/usr/bin/sandbox-exec"))')` で、終了コードが 1、行に `"missing bash_sandboxed"` と `"missing intake_dir_protected"` がある（`ls` は sandbox に拒否されるが、`sandbox-exec` は別の文で失敗する）。

- [ ] **Step 2: 失敗することを確かめる**

sandbox の中では `@needs_sandbox` のテストが飛ばされるので、ここでは確かめられない。直す前に失敗することは、[T0](#t0) の 2 で、きれいな複製の `doctor.sh` を main のものに差し替えて確かめる。ここでは、`python3 -B -m unittest tests.test_doctor` が（3 つを飛ばして）通ることだけを見る。

- [ ] **Step 3: `doctor.sh` に `bash_sandboxed` を足し、`intake_dir_protected` の条件にする**

`LC_ALL=C /usr/bin/sandbox-exec -p '(version 1)(allow default)' /usr/bin/true` の標準エラーを取り（標準出力は捨てる）、コマンドが失敗し、かつ取った文の全体が `sandbox-exec: sandbox_apply: Operation not permitted` のときだけ `report bash_sandboxed 0`、ほかは `report bash_sandboxed 1`。`intake_dir_protected` の今の判定は、`bash_sandboxed` が `ok` でなければ `report intake_dir_protected 1` にする。コメントに、Seatbelt の中では入れ子の sandbox を当てられないことを使っていること、何かの Seatbelt の中なら `ok` になること、sandbox が効いていて `denyRead` がなく、macOS のプライバシーの保護が止めているときは `intake_dir_protected` も `ok` になりうることを書く。

- [ ] **Step 4: sandbox の中で動きを確かめる**

実行（Claude が sandbox の中で）: `mkdir -p "$TMPDIR/kad53-readable" && WORKBOOK_INTAKE_DIR="$TMPDIR/kad53-readable" bash scripts/doctor.sh`
期待: `ok bash_sandboxed`、`ok intake_dir_valid`、`missing intake_dir_protected`（フォルダは読める）。Claude Code の実際の sandbox で `ok bash_sandboxed` になることの確かめ。

- [ ] **Step 5: スキルと README を直す**

- `SKILL.md` の Step 0: 「all seven lines `ok macos`, `ok uvx`, `ok python3`, `ok sandbox_exec`, `ok intake_dir_valid`, `ok bash_sandboxed` and `ok intake_dir_protected`」にする。
- README（日英）の項目の並び 2 か所に `bash_sandboxed` を足す。トラブルシューティングの説明:
  - `bash_sandboxed`（Bash が sandbox の中で動いていない。sandbox が無効、または必須の設定がない）
  - `intake_dir_protected` の説明を、「sandbox の中の Bash による受取用フォルダの一覧が、`Operation not permitted` で拒否されなかった（必須の設定がない、sandbox が無効、フォルダがない）」にし、続けて限界を書く: 何かの Seatbelt の中なら `bash_sandboxed` は `ok` になり、Claude Code の sandbox とほかのものを見分けない。sandbox が効いていて受取用フォルダの `denyRead` がなく、macOS のプライバシーの保護（書類のフォルダなど）が一覧を止めているときも、`intake_dir_protected` は `ok` になる（このときも Read の確かめと `/sandbox` の確かめは別に行われる）。

- [ ] **Step 6: すべて通ることを確かめる**

実行: `python3 -B -m unittest discover -s tests -t .` と `shellcheck scripts/*.sh`
期待: どちらも失敗なし（`@needs_sandbox` のテストは飛ばされる）。

- [ ] **Step 7: コミットする**

```bash
git add scripts/doctor.sh skills/analyze/SKILL.md README.md README.ja.md tests/test_doctor.py
git commit -m "fix: report the intake folder as protected only when Bash runs in a sandbox"
```

本文: プライバシーの保護も `Operation not permitted` を返しうること、入れ子の `sandbox-exec` で見分けること、残る場合。

<a name="task-3"></a>

## Task 3. ドキュメントの確かめと、runbook の D5・D6

**変えるファイル:** `docs/work/20261129_KAD-53_strengthen-checks/research-claude-code-docs.md`（作る）、`docs/runbooks/maintenance.md`（「Claude Code の前提を確かめ直す手順」の「付録を写すときは、次も変える」の箇条書き）

- [ ] **Step 1: ドキュメントの文を、ページで確かめる**

web-fetch のエージェントに、次をページの文のまま引かせる。設計の調査で要約から引いた文（[S]）を、書く前に確かめるため。

1. [mcp](https://code.claude.com/docs/en/mcp.md) の "Scope hierarchy and precedence": 優先順、名前とコマンド・URL での重複の判定、「上位の有効なサーバー」の文。
2. 同じページの "Disable a server without removing it" と "Server status": `disabledMcpServers` の対象（local スコープのサーバーを含むか）。
3. 同じページの `claude mcp add-json` の書き方と、`--scope local`。
4. [managed-settings](https://code.claude.com/docs/en/managed-settings.md) の "Read the source in /status" と "Where each mechanism stores the policy"（macOS の plist の場所と、中身の見方）、"Check that a policy is in force"。
5. [settings](https://code.claude.com/docs/en/settings.md) の "Confirm what loaded"。

結果を `research-claude-code-docs.md` に書く（YAML ヘッダーは `status: in-progress`、`created: 2026-11-29`。問いごとに、引いた文・ページ・節・確かめた日）。要約と違う文があれば、設計の D4・D6 に照らして、人に伝える。

- [ ] **Step 2: runbook に D5 を足す**

「付録を写すときは、次も変える」に、次の内容の項目を足す: probe は、確かめたコミットのきれいな複製から入れる（`D="$(mktemp -d)" && git clone -q --no-local <repo> "$D/repo" && git -C "$D/repo" checkout -q <確かめたコミットの完全な SHA>`）。付録の `<repo>`（`marketplace add`、`--settings`、`.mcp.json` を写す元）は、すべて `$D/repo` に読み替える。ローカルのディレクトリのマーケットプレイスは、写されずにその場所から動くので、複製は probe を外すまで残し、外した後に消す。理由として、作業ツリーのままだと、追跡していないファイルや、確かめた後に変わった中身が入ることを書く（[版を上げる手順](../../runbooks/maintenance.md#bump)のテストと同じ方針）。

- [ ] **Step 3: runbook の managed settings の項目を D6 にする**

今の「managed settings は外せない。確かめる前に、managed settings に sandbox・permissions・MCP・フックのキーがないことを見る。あれば、それと合わさった結果として控える。」を、Step 1 で確かめた文に基づいて、次の内容にする: `/status` の Status のタブの `Setting sources` の行を控える。managed settings の項目がなければ、managed settings は効いていない。あれば、括弧の中の届き方を控え、届き方に合った場所で中身を見て、sandbox・permissions・MCP・フックのキーがないことを確かめる（この行は、どのキーがどこから来たかは示さない）。`claude doctor` で、捨てられた設定がないことを見る。`managed-mcp.json` がないことを見る。キーがあれば、それと合わさった結果として控える。

- [ ] **Step 4: 確かめる**

実行: `python3 -B -m unittest discover -s tests -t .` と、アンカーとリンクの確かめ（`design.md` のときと同じスクリプトを、runbook と `research-claude-code-docs.md` に当てる）
期待: 失敗なし。重複のアンカーと、ないリンク先がない。

- [ ] **Step 5: コミットする**

```bash
git add docs/runbooks/maintenance.md docs/work/20261129_KAD-53_strengthen-checks/research-claude-code-docs.md
git commit -m "docs: install the probe from a clean clone and check managed settings with /status"
```

<a name="task-4"></a>

## Task 4. 人の確かめ（T0〜T4）

Task 3 のコミットの完全な SHA を確かめ、次の手順を人に渡す。人は通常のターミナルで行い、終わったら知らせる。Claude は `<repo>/tmp/kad53/` のファイルを読み、`test-report.md` に書く。Claude Code の画面に出た文は、言い換えずにそのまま控えてもらう。

<a name="t0"></a>

### T0. 準備と、全体のテスト

1. 複製を作り、全体のテストを動かす。

   ```sh
   SHA=<Task 3 のコミットの完全な SHA>
   mkdir -p <repo>/tmp/kad53 && O=<repo>/tmp/kad53
   D="$(mktemp -d)" && git clone -q --no-local <repo> "$D/repo" && git -C "$D/repo" checkout -q "$SHA" && echo "D=$D"
   cd "$D/repo" && WORKBOOK_INTAKE_REQUIRE_SANDBOX=1 "$(xcode-select -p)/usr/bin/python3" -B -m unittest discover -s tests -t . -v > "$O/t0-tests.txt" 2>&1; echo "exit=$?" >> "$O/t0-tests.txt"
   git -C "$D/repo" show 440d6e4:scripts/doctor.sh > "$D/doctor-main.sh"
   ```

   見るもの: `t0-tests.txt` の最後が `exit=0`。`440d6e4` は、この作業の前の main（KAD-45 のマージ）。ここまでのシェルの変数（`SHA`・`O`・`D`）は、T1〜T4 でも使う。別のターミナルで行うときは、同じ値を入れ直す。

2. 新しいテストが、直す前の `doctor.sh` で失敗することを見る（Task 1・2 の Step 2 の、Seatbelt を使う分）。複製の `doctor.sh` を main のものに差し替えてテストを動かし、戻す。

   ```sh
   cp "$D/doctor-main.sh" "$D/repo/scripts/doctor.sh"
   cd "$D/repo" && WORKBOOK_INTAKE_REQUIRE_SANDBOX=1 "$(xcode-select -p)/usr/bin/python3" -B -m unittest tests.test_doctor -v > "$O/t0-before-fix.txt" 2>&1; echo "exit=$?" >> "$O/t0-before-fix.txt"
   git -C "$D/repo" checkout -q -- scripts/doctor.sh && git -C "$D/repo" status --short
   ```

   見るもの: `t0-before-fix.txt` で、Task 1 と Task 2 で足したテスト（6 つ）が失敗し、ほかは通る。最後の `git status --short` が何も出さない（差し替えを戻した）。

<a name="t1"></a>

### T1. プライバシーの保護（D1）

1. システム設定の「プライバシーとセキュリティ」で、「ファイルとフォルダ」の「書類」フォルダと「フルディスクアクセス」のどちらも許していないターミナルのアプリを選ぶ（ふだんのアプリが許しているなら、ターミナル.app などの別のアプリ）。選んだアプリの名前を控える。
2. Finder で `~/Documents/workbook-intake-tcc-probe` を作り、中に短いテキストのファイル `probe-note.txt` を置く（中身は何でもよい）。
3. 1 のアプリで次を実行する。書類のフォルダへのアクセスを求める画面が出たら「許可しない」を選び、画面が出たかを控える。

   ```sh
   F="$HOME/Documents/workbook-intake-tcc-probe"
   WORKBOOK_INTAKE_DIR="$F" /bin/bash "$D/doctor-main.sh" > "$O/t1-main.txt" 2>&1; echo "exit=$?" >> "$O/t1-main.txt"
   WORKBOOK_INTAKE_DIR="$F" /bin/bash "$D/repo/scripts/doctor.sh" > "$O/t1-new.txt" 2>&1; echo "exit=$?" >> "$O/t1-new.txt"
   /usr/bin/sandbox-exec -p '(version 1)(allow default)' /usr/bin/true > "$O/t1-nest.txt" 2>&1; echo "exit=$?" >> "$O/t1-nest.txt"
   "$(xcode-select -p)/usr/bin/python3" -I -c 'import sys; open(sys.argv[1], "rb").read(1); print("read ok")' "$F/probe-note.txt" > "$O/t1-python.txt" 2>&1; echo "exit=$?" >> "$O/t1-python.txt"
   ```

4. 終わったら、Finder で `~/Documents/workbook-intake-tcc-probe` を消す。1 のアプリの「書類」フォルダの許可は、必要なら、システム設定で戻す。

見るもの: `t1-main.txt` に `ok intake_dir_protected` があるか（Issue の仮説）。`t1-new.txt` に `missing bash_sandboxed` と `missing intake_dir_protected` があるか。`t1-nest.txt` が `exit=0` か。`t1-python.txt` が `Operation not permitted` で失敗するか（フックも読めない見込み）。

<a name="t2"></a>

### T2. プラグインの xlide が外れる条件と直し方（D4・D5）

本物のプラグインを入れていない、空の作業用のディレクトリで行う。そのフォルダと親のフォルダに `.mcp.json` がないことを確かめる。

```sh
W="$HOME/tmp/kad53-probe" && mkdir -p "$W" && cd "$W" && ls -a
mkdir -p ~/workbook-intake-probe
jq '.plugins["workbook-intake@workbook-intake"]' ~/.claude/plugins/installed_plugins.json > "$O/t2-real-before.json"
claude plugin marketplace add "$D/repo/dev/probe/workbook-intake" --scope local
claude plugin install workbook-intake@workbook-intake-probe --scope local
jq -c '.mcpServers.xlide' "$D/repo/dev/probe/workbook-intake/mcp/xlide.json" > "$O/t2-def.json"
claude mcp add-json --scope local probe-xlide-copy "$(cat "$O/t2-def.json")"
```

`claude mcp add-json` の書き方が Task 3 の調査と違えば、調査のとおりに読み替える。

1. `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude` で起動し、`/mcp` に出るサーバーの名前と状態をすべて控える（`plugin:workbook-intake:xlide` と `probe-xlide-copy` があるか）。`probe-xlide-copy` を選んで、出たコマンドの表示を控える。`probe-xlide-copy` を、`/mcp` で切る。`/exit` で閉じる。
2. 同じコマンドで起動し直し、`/mcp` を控える（切ったサーバーが重複に数えられなければ、プラグインのものが出る）。閉じる。`jq --arg p "$W" '.projects[$p].disabledMcpServers' ~/.claude.json > "$O/t2-disabled.json"` を実行する。
3. `claude mcp remove probe-xlide-copy --scope local` を実行し、同じコマンドで起動し直して `/mcp` を控える。閉じる。
4. project スコープで、名前の違うサーバーを試す。`jq '{mcpServers: {"probe-xlide-copy2": .}}' "$O/t2-def.json" > "$W/.mcp.json"` で `.mcp.json` を作り、同じコマンドで起動する。プロジェクトの MCP サーバーを使うかを聞かれたら許可し、`/mcp` を控える。閉じる。次に `printf '{"disabledMcpjsonServers": ["probe-xlide-copy2"]}\n' > "$O/t2-disable.json"` を作り、`WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude --settings "$O/t2-disable.json"` で起動して `/mcp` を控える。閉じて、`rm "$W/.mcp.json"` で消す。

<a name="t3"></a>

### T3. `~/.claude.json` の MCP のサーバー（D7）と `/status`（D6）

T2 の作業用のディレクトリのまま、probe を入れた状態で行う。

1. `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude` で起動し、`/mcp` に出る user スコープのサーバー（たとえば `playwright`）を控える。閉じる。1 つもなければ、そう控える（そのときは 2 で判断できない）。
2. `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe' claude --setting-sources project,local` で起動し、`/mcp` を控える（1 の user スコープのサーバーが出るか）。`/status` の Status のタブの `Setting sources` の行を、そのまま控える。閉じる。
3. `claude doctor > "$O/t3-doctor.txt" 2>&1` を実行する。

片付け:

```sh
cd "$W"
claude plugin uninstall workbook-intake@workbook-intake-probe --scope local
claude plugin marketplace remove workbook-intake-probe
jq '.plugins["workbook-intake@workbook-intake"]' ~/.claude/plugins/installed_plugins.json > "$O/t2-real-after.json"
```

`t2-real-before.json` と `t2-real-after.json` が同じことを見る。作業用のディレクトリは消してよい。

<a name="t4"></a>

### T4. 新しい Step 0 が実際のセッションで通る（D1・D2）

ふだんの設定（README の必須の設定を含む）のまま、本物のプラグインを入れていない空のフォルダで行う。受取用フォルダは、ふだん使うもの（`WORKBOOK_INTAKE_DIR` を付けるなら、ふだんと同じ値）。

```sh
mkdir -p "$HOME/tmp/kad53-t4" && cd "$HOME/tmp/kad53-t4" && claude --plugin-dir "$D/repo"
```

`/workbook-intake:analyze` を始める。`xlide_doctor` の許可の確認が出たら「いいえ」を選ぶ。ファイルの名前を尋ねられたら、答えずにやめる。`doctor.sh` のツールの出力を開き、出た行をそのまま控える（7 つの `ok` の行が出れば、複製の `doctor.sh` が動いている。5 つなら、本物のプラグインのものが動いている）。Read と `xlide_doctor` が拒否されたときの文も控える。スキルが途中で止まったら、止まった理由をそのまま控える。

最後に、`$D` と `~/tmp/kad53-t4` は消してよい（Task 5 で T4 をやり直すことになったら、作り直す）。

<a name="task-5"></a>

## Task 5. 確かめの結果を文書にする（D1・D4・D7）

**変えるファイル:** `README.ja.md`・`README.md`（トラブルシューティングの手順 5、「プロジェクトの xlide」、「プラグインを外す」、`doctor.sh` の項目）、`docs/runbooks/maintenance.md`（「付録を写すときは、次も変える」と、比べる値の表）、`docs/work/20261129_KAD-53_strengthen-checks/test-report.md`（作る）

- [ ] **Step 1: 試験記録を書く**

`test-report.md`（`status: in-progress`）に、T0〜T4 の結果を、ファイルの中身と人が控えた文のとおりに書く。設計の見込みと違う結果は、違うと書く。

- [ ] **Step 2: 結果が設計の前提を崩していないか確かめる**

次のどれかに当たれば、文書を直す前に、人に伝えて判断を求める。

- T0 が失敗した。
- T1 の `t1-nest.txt` が `exit=0` でない（sandbox の外でも入れ子の確かめが失敗し、`bash_sandboxed` が当てにならない）。
- T4 で、スキルが `doctor.sh` の項目で止まった。

- [ ] **Step 3: README の手順 5 と「プロジェクトの xlide」を直す（D4）**

- 手順 5 の条件を、「`/mcp` に `plugin:workbook-intake:xlide` がなく、名前によらず、xlide-mcp を同じ `uvx` のコマンドで動かすサーバーがある」にする。コマンドの見方は、T2 の 1 で控えた表示に合わせる。
- 「プロジェクトの xlide」: 重複は名前ではなくコマンドで判定されること（Task 3 で確かめた文と、T2 の 4 の結果）を書き、スコープごとの直し方にする。project は `disabledMcpjsonServers` にそのサーバーの名前。local と user は、T2 の 2 でプラグインのものが戻ったなら `/mcp` で切る（`~/.claude.json` のプロジェクトごとの記録）、戻らなかったなら `claude mcp remove <name> --scope <scope>`。user スコープは試していないので、ドキュメントに頼ることを書く。
- 「プラグインを外す」: `/mcp` で切る直し方を書いたときは、`disabledMcpjsonServers` の項目と同じく、切ったままにする理由を書く。
- 日英を同じ内容にする。

- [ ] **Step 4: README の `doctor.sh` の項目に、T1 の結果を足す（D1）**

`t1-python.txt` が `Operation not permitted` で失敗したときだけ、`intake_dir_protected` の限界の文に「このとき、フックも受取用フォルダのファイルを読めないので、ブックは解析できない（2026-11-29、macOS <版> で確かめた）」の内容を足す。macOS の版は人に聞く。

- [ ] **Step 5: runbook に D7 の結果を書く**

T3 の 2 で user スコープのサーバーが出たなら、「付録を写すときは、次も変える」に、始める前に `/mcp` を見て、probe のもの以外のサーバーを控え、同じコマンドの xlide があれば止めることを足す。出なかったなら、`--setting-sources project,local` で `~/.claude.json` の user スコープのサーバーが外れたこと（日付と版）を書く。どちらでも、比べる値の表の「プロジェクトの同じコマンドの xlide」の行に、T2 の結果（名前によらないこと、local スコープの直し方）を足す。

- [ ] **Step 6: 確かめる**

実行: `python3 -B -m unittest discover -s tests -t .` と、アンカーとリンクの確かめ（README 2 つ、runbook、作業文書）
期待: 失敗なし。

- [ ] **Step 7: コミットする**

```bash
git add README.md README.ja.md docs/runbooks/maintenance.md docs/work/20261129_KAD-53_strengthen-checks/
git commit -m "docs: widen the duplicate xlide check and record the probe re-check results"
```

<a name="task-6"></a>

## Task 6. 版を上げる（D8）

- [ ] **Step 1:** `.claude-plugin/plugin.json` の `version` を `"0.1.2"` にする。
- [ ] **Step 2:** 実行: `claude plugin validate . --strict`。期待: エラーなし。sandbox の中で動かなければ、人に通常のターミナルで頼む。
- [ ] **Step 3:** 実行: `python3 -B -m unittest discover -s tests -t .`。期待: 失敗なし。
- [ ] **Step 4:** コミットする。

```bash
git add .claude-plugin/plugin.json
git commit -m "chore: bump the plugin version to 0.1.2"
```

本文: 0.1.1 の後に入った変更（MCP の定義の移動、KAD-43、この作業）を届けるため。

<a name="task-7"></a>

## Task 7. レビューと PR

1. `/review` で、ブランチの差分を見る。指摘の採否を `test-report.md` に書き、採用したものを直す。`doctor.sh` かスキルを変えたら、T4 をやり直す。
2. `doctor.sh` とスキルは、sandbox の守りを確かめる部分なので、`/security-review` を行う。
3. Codex のレビュー（`/codex-handoff review`）を、人に提案する。行うなら、結果を `test-report.md` に記録し、採否を整理する。
4. 作業文書の `status` を `done` にする（`research-claude-code-docs.md`・`test-report.md`・`design.md`・`plan.md`）。PR の後の確かめを書く余地を残すため、`test-report.md` は PR の後の確かめを書いてから `done` にする。
5. ブランチの差分を `/crit-review` で開き、`approved: true` が返るまで push も PR の作成もしない。
6. `cc-safe-push` で push し、`cc-safe-pr create` で PR を作る（題と本文は英語）。`gh pr checks` で CI を確かめる。
7. Linear の KAD-53 のチェックリストと、②(b) を行わない理由のコメントは、文面を人に見せてから書く。

<a name="rollback"></a>

## 戻し方

- マージの前: コミットを revert する。
- マージの後、Release の前: マージコミットを revert する PR を作る。
- Release の後: 0.1.2 は直せない（immutable）。直した 0.1.3 を出す。`doctor.sh` が止まりすぎる（たとえば、ある環境で `bash_sandboxed` が `ok` にならない）ときは、利用者は 0.1.1 の SHA に固定を戻せる（README の固定の手順）。
