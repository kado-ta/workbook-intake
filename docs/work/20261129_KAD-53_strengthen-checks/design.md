---
status: in-progress
created: 2026-11-29
---

# スキルの最初の確かめと、保守の確かめ直しの手順を強める設計（KAD-53）

<a name="related"></a>

## 関連

- 課題: KAD-53（Linear）。KAD-45 から分けた 2 項目と、KAD-45 の PR（[kado-ta/workbook-intake#9](https://github.com/kado-ta/workbook-intake/pull/9)）の `/review` で後の候補にした 4 項目
- 前の作業: [KAD-45 の計画](../20261129_KAD-45_readme-accuracy/plan.md)、[KAD-45 の試験記録の `/review`](../20261129_KAD-45_readme-accuracy/test-report.md#review)
- 土台: KAD-43（`doctor.sh` が `/bin/ls` を絶対パスで呼ぶ）
- 変える見込みのもの: `scripts/doctor.sh`、`skills/analyze/SKILL.md`、[README.ja.md](../../../README.ja.md)、[README.md](../../../README.md)、[docs/runbooks/maintenance.md](../../runbooks/maintenance.md)、`.claude-plugin/plugin.json`、`tests/test_doctor.py`、`tests/test_readme.py`、`tests/test_skill_and_agent.py`

<a name="intent"></a>

## 目的と理由

スキルの最初の確かめ（Step 0）は、守りがそろっていることを確かめてから、ファイルの名前を尋ねる。README のインストールの最後の確かめは、そこまで進むことを「sandbox が Bash による受取用フォルダの読み取りを拒否する」証拠として使う。この確かめが、守りがないのに通る場合と、使えない設定なのに先まで進む場合を減らす。

保守の確かめ直し（runbook の「Claude Code の前提を確かめ直す手順」）と、トラブルシューティングでは、結果に作者の環境が混ざる余地と、診断の抜けを減らす。

<a name="goals"></a>

## 目標・目標外・やってはいけないこと

目標:

1. Bash が sandbox の中で動いていないとき、`doctor.sh` が `ok intake_dir_protected` を出さない（Issue の 1 つ目）。
2. フックが `intake_dir_invalid` で拒否する受取用フォルダを、`doctor.sh` が Step 0 で止める（Issue の 2 つ目の前半）。
3. トラブルシューティングの手順 5 が、名前やスコープによらず、同じコマンドの xlide のサーバーに当たる。スコープごとの直し方を、確かめたうえで書く。
4. 確かめ直しで、probe を確かめたコミットのきれいな複製から入れる。
5. 確かめ直しの前に managed settings が混ざらないことを、ドキュメントにある方法で確かめる。
6. probe のセッションに、`~/.claude.json` の MCP のサーバーが混ざるかを確かめ、混ざるなら runbook の確かめに足す。

目標外:

- xlide の実際の root との照合を早めること（Issue の 2 つ目の後半）。[D3](#d3) のとおり、行わない。
- フック（`hooks/`）の変更。
- sandbox が効いているのに受取用フォルダの `denyRead` がなく、プライバシーの保護が止めている場合の見分け（[D1](#d1) の残り）。

やってはいけないこと:

- 今は止まる状態で、先へ進むようになる変更。どの変更も、止まる場合を足すだけにする。
- スキルの Step 0 の `wrong_caller` の確かめを弱めること。この確かめは、フックが動いていることと、mod が呼び出しに自分で答えていないことを確かめる、唯一の手段である。
- `doctor.sh` が受取用フォルダの中身を読むこと、名前を出すこと。

<a name="constraints"></a>

## 制約

- `doctor.sh` は Bash の sandbox の中で動く。ほかのプロセスを見られない。コマンドは絶対パスで呼び、出力を `LC_ALL=C` で比べる（KAD-43）。
- `tests/test_doctor.py` は macOS だけで動く。Seatbelt を使うテスト（`needs_sandbox`）は、sandbox の中では入れ子になるので動かない。通常のターミナルか CI で動かす。
- README は日英を同じ内容にする。`tests/test_readme.py` は、`doctor.sh` の項目の名前が両方の README にあることを確かめる。
- Claude Code は `plugin.json` の `version` で更新を判断する。スキルと `doctor.sh` の変更を利用者に届けるには、版を上げる。行うのは、runbook の「版を上げる手順」の、`version` を上げる項目から後（マージ・タグ・Release・自分の固定の更新）。その前の「実機で確かめる」の項目（元の設計の完了条件の通しの確かめ）は、フックを変えないので行わず、Step 0 だけを [T4](#t4) で確かめる（実装する人の判断）。
- コミットメッセージ、PR の題と本文は英語（AGENTS.md）。

<a name="approaches"></a>

## 考えた案

<a name="approaches-privacy"></a>

### 1. プライバシーの保護による `ok`（Issue の 1 つ目）

| 案 | 内容 | 防げないこと |
| --- | --- | --- |
| X（採用） | `Operation not permitted` の行に加えて、入れ子の `sandbox-exec` が失敗することを条件にする | sandbox は効いているが `denyRead` がなく、プライバシーの保護が止めている場合 |
| Y | 親のフォルダの一覧が取れることを条件にする | 受取用フォルダが `~/Documents` などの保護される場所そのものの場合。親まで `denyRead` していると止まる |
| Z | README に注意を書くだけ | すべて |

作者が X を選んだ（2026-11-29）。Issue の場面（sandbox が効いていない）にそのまま当たり、仕組みが単純なため。

<a name="approaches-root"></a>

### 2. xlide の root との照合を早める（Issue の 2 つ目の後半）

| 案 | 内容 | 欠点 |
| --- | --- | --- |
| A（採用） | 早めない。理由を記録する | 止まるのが入力の確認の後になる |
| B | Step 0 でアナリストを `xlide_doctor` のためだけに起動し、照合する | 解析のたびにサブエージェントの起動が 1 回増える。スキルの手順が長くなる |
| C | メインの会話からの `xlide_doctor` をフックが許す | `wrong_caller` の確かめがなくなる（[やってはいけないこと](#goals)） |

作者が A を選んだ（2026-11-29）。root がずれるのは設定を誤ったときだけで、そのときもファイルを読む前に止まるため。

<a name="approaches-docs"></a>

### 3. 文書の 4 項目

どれも、確かめた事実を書くほかに案がない。確かめ方だけを [D4](#d4)〜[D7](#d7) に書く。

<a name="design"></a>

## 設計

<a name="d1"></a>

### D1. `doctor.sh` に `bash_sandboxed` を足し、`intake_dir_protected` の条件にする

- 新しい項目 `bash_sandboxed`。`LC_ALL=C /usr/bin/sandbox-exec -p '(version 1)(allow default)' /usr/bin/true` を動かす。失敗し、かつ標準エラーの全体が `sandbox-exec: sandbox_apply: Operation not permitted` のときだけ `ok`。成功したとき、ほかの文で失敗したときは `missing`。
  - 事実: このセッション（Claude Code の sandbox の中）で、この行で失敗した（終了コード 71。2026-11-29）。Seatbelt の中では、入れ子の sandbox を当てられないため。
  - 推測: sandbox の外では成功する。[T1](#t1) で確かめる。
- `intake_dir_protected` は、`bash_sandboxed` が `ok` で、かつ今の `ls` の行が一致するときだけ `ok` にする。README の「sandbox が拒否した」の意味を保つため。
- 項目を分ける理由: 「sandbox の外」を CI で作れ、直す前に失敗するテストを書けるため（プライバシーの保護による `Operation not permitted` は CI で作れない）。出力からも、sandbox がないのか、`denyRead` がないのかを見分けられる。
- 残るもの: 何かの Seatbelt の中なら `ok` になる。Claude Code の sandbox とほかのもの（たとえば、App Sandbox の中のターミナル）を見分けない。sandbox が効いていて `denyRead` がなく、プライバシーの保護が止めている場合も `ok` になる。README の `doctor.sh` の項目の説明に、この 2 つを書く。
- 期待する見込み（推測）: 書類のフォルダへのアクセスが許されていないとき、同じターミナルから動くフックと xlide も読めない。そうなら、誤って `ok` が出ても、そのあいだはブックを読めない。[T1](#t1) で確かめ、結果を README の説明に反映する。

<a name="d2"></a>

### D2. `doctor.sh` に `intake_dir_valid` を足す

- `hooks/intake_common.py` の `resolve_in_intake()` の、フォルダの判定と同じ規則にする。`:` を含む、絶対パスでない、`/` そのもの、symlink、ディレクトリでない、実体のパスが `/`、のどれかなら `missing`。判定には、`doctor.sh` が既に作っている値（`~` を展開し、末尾の `/` を落としたもの）を使う。
- 規則がずれないよう、テストで、いくつかの値について `doctor.sh` の判定とフックの判定（`resolve_in_intake()` が `intake_dir_invalid` を返すか）が一致することを確かめる。
- 既に分かっている違い: `~user/...` を、Python は展開し、`doctor.sh` は展開しない。`doctor.sh` は絶対パスでないとして止めるので、止まる側にずれる。コードのコメントに書く。
- スキルの Step 0 は、`ok` の行を 7 つ（今の 5 つと、`bash_sandboxed`・`intake_dir_valid`）求める。README の `doctor.sh` の項目の一覧にも足す。

<a name="d3"></a>

### D3. xlide の root との照合は早めない

[考えた案の 2](#approaches-root) のとおり。フックもスキルも変えない。Linear の KAD-53 に、理由を書いて閉じる。

<a name="d4"></a>

### D4. トラブルシューティングの手順 5 と「プロジェクトの xlide」

- ドキュメント（[mcp](https://code.claude.com/docs/en/mcp.md) の "Scope hierarchy and precedence"）によると、MCP のサーバーの優先順は local・project・user・プラグイン・claude.ai のコネクタ。3 つのスコープの間は名前で、プラグインはコマンドか URL で重複を判定し、上位にある有効なサーバーと同じなら、プラグインのものはつながない。この節の文は、調査のエージェントが要約から引いたもので、書く前にページで確かめる。
- 手順 5 の条件: `/mcp` に `plugin:workbook-intake:xlide` がなく、名前によらず、同じ `uvx` のコマンドで xlide を動かすサーバーがあるとき。
- 「プロジェクトの xlide」の節（日英）を、スコープごとの直し方にする。
  - project（`.mcp.json`）: 今のまま、`disabledMcpjsonServers` にそのサーバーの名前を書く。
  - local・user（`~/.claude.json`）: `disabledMcpjsonServers` は効かない（ドキュメントでは `.mcp.json` のサーバーだけ）。`/mcp` で切ったサーバーを重複に数えないなら、`/mcp` で切る（`~/.claude.json` のプロジェクトごとの `disabledMcpServers` に入る）。数えるなら、`claude mcp remove <name> --scope <scope>` で外す。どちらかは [T2](#t2) で決める。
- 「プラグインを外す」の節で、`disabledMcpjsonServers` を残す理由と同じことが、`/mcp` で切ったものにも当てはまるなら、同じように残すよう書く。
- フックの matcher（`mcp__.*__xlide_.*`）は、名前の違う xlide のサーバーのツールにも当たる。そのため、「サブエージェント以外からの xlide の呼び出しは、フックがすべて拒否する」の文は、名前によらず保たれる。

<a name="d5"></a>

### D5. probe を、確かめたコミットのきれいな複製から入れる

- runbook の「付録を写すときに変えること」に足す。`D="$(mktemp -d)" && git clone -q --no-local <repo> "$D/repo" && git -C "$D/repo" checkout -q <確かめたコミットの完全な SHA>` で複製を作る。付録の `<repo>`（`marketplace add`、`--settings`、`.mcp.json` を写す元）は、すべて `$D/repo` に読み替える。
- ローカルのディレクトリのマーケットプレイスは、写されずにその場所から動く（runbook の比べる値の表）。そのため、複製は probe を外すまで残し、外した後に消す。

<a name="d6"></a>

### D6. managed settings が混ざらないことの確かめ方

runbook の「managed settings に sandbox・permissions・MCP・フックのキーがないことを見る」を、次の内容にする。文と項目は、書く前に [managed-settings](https://code.claude.com/docs/en/managed-settings.md) と [settings](https://code.claude.com/docs/en/settings.md) のページで確かめる。

- `/status` の Status のタブの `Setting sources` の行を見る。managed settings の項目がなければ、managed settings は効いていない。あれば、括弧の中の届き方（remote・plist・file など）を控え、その中身に sandbox・permissions・MCP・フックのキーがないことを確かめる。この行は、どのキーがどのファイルから来たかは示さない。
- `claude doctor` で、捨てられた設定がないかを見る。
- `managed-mcp.json`（`/Library/Application Support/ClaudeCode/`）がないことを見る。

<a name="d7"></a>

### D7. probe のセッションと `~/.claude.json` の MCP のサーバー

- ドキュメントには、`--setting-sources` が `~/.claude.json` の MCP のサーバーに効くかは書かれていない。`--strict-mcp-config` はプラグインのサーバーも外すので、probe には使えない。
- [T3](#t3) で確かめる。混ざるなら、runbook に「始める前に `/mcp` を見て、probe のもの以外のサーバーを控える。同じコマンドの xlide があれば止める」を足す。混ざらないなら、確かめた日と版を runbook に書く。

<a name="d8"></a>

### D8. 版を上げる

`.claude-plugin/plugin.json` の `version` を `0.1.1` から `0.1.2` に上げる。マージの後のタグと Release は、runbook のとおり作者が行う。

- 事実: タグ `v0.1.1` の後に、MCP の定義を `.mcp.json` から `mcp/xlide.json` に移したコミット（`f9acc1d`）と KAD-43（`41f5f7a`）が、版を上げずにマージされている。0.1.2 は、定義を移した後の最初の版になる。
- runbook の比べる値の表（「プラグインの MCP の定義の場所」の行）は、この版を出すときに、0.1.1 からの `claude plugin update` の後にも `/mcp` に `plugin:workbook-intake:xlide` が出ることを確かめるよう求めている。作者の判断（2026-11-29）で、Release の後に、runbook の「自分の固定を更新する」手順の中で確かめる。利用者と同じ GitHub の経路で試せるため。更新すると、記録の `installPath` が新しい版のものに変わる（runbook の比べる値の表）ので、T4 の `--plugin-dir` と同じく、新しい場所から読み込まれる見込み（推測）。出なければ、0.1.3 で直して出し直す（Release は immutable なので、0.1.2 は直せない）。このリスクは受け入れる。

<a name="human-checks"></a>

## 人が行う確かめ

通常のターミナルで、1 回にまとめて行う。手順の詳細は計画に書く。`doctor.sh` は、確かめたコミットのきれいな複製から動かす。

<a name="t1"></a>

### T1. プライバシーの保護（D1）

書類のフォルダへのアクセスを許していないターミナルのアプリで、sandbox なしで行う。書類のフォルダの下に、ダミーのファイルだけを置いた受取用フォルダを Finder で作る。見るもの:

1. main の `doctor.sh` が `ok intake_dir_protected` を出すか（Issue の仮説）。
2. 直した `doctor.sh` が `missing bash_sandboxed` と `missing intake_dir_protected` を出すか。
3. Command Line Tools の `python3`（フックが使うもの）が、フォルダの中のファイルを開けるか（D1 の見込み）。

<a name="t2"></a>

### T2. プラグインの xlide が外れる条件と直し方（D4・D5）

probe を、D5 の手順で、きれいな複製から入れる。作業用のディレクトリの local スコープに、名前が `xlide` ではなく、probe と同じコマンドのサーバーを足す。見るもの: プラグインのものが `/mcp` から外れるか。`/mcp` でそのサーバーを切って起動し直すと戻るか。`claude mcp remove` で戻るか。user スコープは、ほかのセッションに響くので試さない。user も local と同じ扱いになることは、ドキュメントに頼る。

<a name="t3"></a>

### T3. `~/.claude.json` の MCP のサーバー（D7）と `/status`（D6）

`--setting-sources project,local` で起動した probe のセッションで、作者の user スコープの MCP のサーバーが `/mcp` に出るかを見る。あわせて、`/status` の `Setting sources` の行を控える。

<a name="t4"></a>

### T4. 新しい Step 0 が実際のセッションで通る（D1・D2）

空のフォルダで、作者のふだんの設定（README の必須の設定を含む）のまま、`claude --plugin-dir <きれいな複製>` を起動する。`/workbook-intake:analyze` を始め、`doctor.sh` が 7 つの `ok` の行を出し、ファイルの名前を尋ねるところまで進むことを見る。名前は答えずにやめる。README の必須の設定だけの場合は試さない。入れ子の `sandbox-exec` が失敗するのは、Seatbelt の中にいるかで決まり、設定のキーの違いによらない見込みのため（推測）。

<a name="done"></a>

## 完了条件

1. `doctor.sh` が `bash_sandboxed` と `intake_dir_valid` を出し、`intake_dir_protected` は `bash_sandboxed` が `ok` のときだけ `ok` になる。これを確かめるテストが、直す前に失敗し、直した後に通る。`intake_dir_valid` とフックの判定が一致することを、テストで確かめる。
2. スキルの Step 0 が 7 つの `ok` の行を求め、README（日英）が 2 つの項目を説明する。
3. T1〜T4 の結果が試験記録にあり、README の手順 5 と「プロジェクトの xlide」、runbook の D5〜D7 の文が、その結果とドキュメントに合っている。
4. `python3 -B -m unittest discover -s tests -t .` が通る。Seatbelt のテストを含めた全体のテストが、通常のターミナルの、きれいな複製で通る。PR の CI（linux と macOS）が通る。
5. `plugin.json` の `version` が `0.1.2`。`claude plugin validate . --strict` が通る。
6. 作業文書・README・runbook のアンカーが一意で、リンクの参照先がある。

<a name="left"></a>

## 実装する人に任せること

- テストの名前、ケースの選び方、コミットの分け方。
- README と runbook の文の細部（上の内容を保つ範囲で）。
- `doctor.sh` の中での項目の順。ただし、`intake_dir_protected` の判定は `bash_sandboxed` の後に置く。
