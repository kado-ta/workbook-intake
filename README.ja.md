# workbook-intake

[English](README.md)

外から受け取った Excel のブックを、Claude が xlide-mcp で解析する前に、作りの面から検査する Claude Code のプラグインです。

これは xlide-mcp とも NVIDIA SkillSpector とも関係のない、個人のプロジェクトです。
使うときは自己責任でお願いします。安全を保証するものではありません。

> [!WARNING]
> 検査が減らせるリスクは一部です。ブックを開いたり、どこかに送ったりして安全になるわけではありません。使う前に[制限](#limitations)を読んでください。

<a name="overview"></a>

## 何をするか

- xlide が読めるのは、受取用フォルダ 1 つ（既定は `~/workbook-intake`。変える方法は[別の受取用フォルダを使う](#another-folder)）の中だけです。
- xlide がファイルを読む前に、個人情報や機密情報が含まれていないことの確認を求めます。答えはフックが記録し、モデルは答えを選べません。
- そのあと、フックが macOS の Seatbelt（通信も書き込みもできない）の中で、ファイルの作りを検査し、結果を固定の語彙で伝えます。
- xlide を呼べるのは、読み取り用のサブエージェントだけで、使えるのは読み取り用のツールだけです。それ以外の呼び出しはフックが止めます。

このプラグインに xlide のコードは含まれません。xlide-mcp は、固定した版を実行時に PyPI から取得します。

<a name="notes"></a>

## 利用上の注意

読ませたファイルの中身は、モデルへの入力として Anthropic に送られ、手元にも残ることがあります。

1. ファイルの中のものは何でも読めます。コメント、名前の定義、VBA、Power Query、外部リンクのパスなどです。非表示のシートや保護は、隠す仕組みとして働きません。個人情報（氏名・住所・生年月日・収入・借入など）が入ったファイルは、そのまま送ることになります。
2. 会話の記録は手元に平文で残ります（`~/.claude/projects/<project>/*.jsonl`。既定で 30 日。`cleanupPeriodDays` で変えられます）。
3. 顧客や取引先から受け取ったファイルに、Claude を誘導する文（プロンプトインジェクション）が入っていることがあります。xlide は読み取り専用で動き、解析するサブエージェントは Bash も Web も持ちません。ただし、要約を受け取るメインの会話は自分のツールを持っており、誘導されるおそれは残ります。
4. セルの値は、Excel が最後に保存したときの計算結果です。再計算・数式の評価・セルのエラー検査・VBA の静的な解析・正規表現の検索はできません（フックが止めます）。Claude の読み違いもあります。人に出す数字は Excel で照らし合わせてください。
5. ファイルを Anthropic に送ってよいかは、所属の規程や契約で決まります。プラグインは、あなたに確かめて答えを記録するだけで、中身の判断はできません。
6. 確認の答えは、`${CLAUDE_PLUGIN_DATA}/consents/`（`~/.claude/plugins/data/<id>/consents/`。`<id>` はプラグインの識別子の、英数字・`_`・`-` 以外の文字を `-` に置き換えたものです）に、セッションごとに `<セッション ID の SHA-256>.jsonl` というファイルで、平文のまま残ります。各行には、確認を求めたファイルの実際のパス（パスには取引先の名前が入ることがあります）と中身の SHA-256 が入ります。入力の確認の行には、さらに検査の結果と、不合格と警告のコードが入り、警告の確認の行には、さらに警告のコードが入ります。プラグインにこれらを消す処理はありません。Claude Code は、プラグインを最後に入れていた場所から外すときにこのフォルダを消しますが、`--keep-data` を付けた場合は残ります（ほかにも残る場合があります。[plugin uninstall](https://code.claude.com/docs/en/plugins/cli-reference.md#plugin-uninstall) を見てください）。それより前に消すときは、プラグインを使っている Claude Code のセッションがないことを確かめてから、`consents` フォルダを削除してください。フォルダがなくても、次の確認のときに作り直されます。次の分析では、ファイルの確認をもう一度求められます。
7. 守られるのは、受取用フォルダの中のファイルだけです。フォルダの外のコピー（ダウンロード先、メールの添付）とハードリンクは守られず、Claude は別の経路から読めます。コピーではなく、ファイルをフォルダに移してください。

<a name="requirements"></a>

## 必要なもの

- macOS（検査に Seatbelt の `sandbox-exec` を使います）。
- Command Line Tools（`xcode-select --install`。`python3` のため）。
- [uv](https://docs.astral.sh/uv/)（`uvx`）。
- Claude Code 2.1.295 以上（フックの `onFailure` のため）。`plugin.json` の `engines` で宣言していますが、Claude Code が `engines` を読むのは 2.1.323 以降なので、それより古い版では強制されません。マーケットプレイスをコミットの SHA で固定する（[インストール](#install)を見てください）には、2.1.324 以上が要ります。
- xlide は Python 3.15 で動きます。手元になければ、uv が初回の起動で取得します（取得できない環境では xlide のツールが見えません）。固定するのはマイナー版（3.15）だけです。uv が管理する 3.15 があればそれを、なければ PATH の `python3.15` を使います。
- 初回は、`uvx` が Python と固定した版のパッケージを取得するので、通信が要り、時間がかかります。

`scripts/doctor.sh` が、スキルの開始時に必要なものを確かめます。`macos`・`uvx`・`python3`・`sandbox_exec`・`intake_dir_valid`・`bash_sandboxed`・`intake_dir_protected` ごとに `ok <項目>` か `missing <項目>` を出し、最後に `folder <パス>` を出します。

<a name="install"></a>

## インストール

GitHub から入れてください。手元の作業用コピーをマーケットプレイスにして入れないでください。プラグインがそのフォルダの中でそのまま動き、そこで動く sandbox 付きのセッションから書き換えられうるためです。

プラグインは settings を配れないので、[必須の設定](#required-settings)は自分で書きます。プラグインをどちらの範囲で入れても、必須の設定は `~/.claude/settings.json` に書くことを勧めます。プロジェクトの settings に書くと、そのプロジェクトのセッションにしか効かず、ほかのプロジェクトのセッションからは、受取用フォルダを Bash や Read ツールで、確認も検査もなしに読めるためです。ただし、ユーザー設定の `sandbox.enabled: true` は、すべてのプロジェクトの Bash を sandbox の中で動かします。書けるのは作業ディレクトリや一時フォルダなどだけになり、通信はプロキシを通ります。許可していないドメインへの接続は、権限のモードによって、確認を求められるか、拒否されます（`bypassPermissions` のモードでは確認なしに通ります。[sandboxing](https://code.claude.com/docs/en/sandboxing.md)）。すべてのプロジェクトで sandbox を使いたくないときは、少なくとも `Read(...)` の deny と `sandbox.allowUnsandboxedCommands` はユーザー設定に置き、`sandbox` の残りの 2 つ（`enabled` と `denyRead`）は、使うプロジェクトの settings に置きます。`allowUnsandboxedCommands` だけでは、sandbox は有効になりません。その代わり、ほかのプロジェクトが自分で sandbox を有効にしているときは、そこでも sandbox の外でのやり直しができなくなります。`Read(...)` の deny は、sandbox がなくても、Read ツールと、パスを名前で指すファイル操作のコマンド（`cat` など）を止めます。パスを名前で指さないコマンドは止めません（[permissions](https://code.claude.com/docs/en/permissions.md)）。どちらにしても、プロジェクトの settings で sandbox が切られることがあります（[制限](#limitations)）。プラグインの入れ方は、次の 2 通りのどちらかを選びます。

| | すべてのプロジェクトで使う | 1 つのプロジェクトで使う |
| --- | --- | --- |
| プラグインの範囲 | `user`（`claude plugin install` の既定） | `local` |
| 必須の設定を書くファイル | `~/.claude/settings.json` | `~/.claude/settings.json`（勧める）。すべてのプロジェクトで sandbox を使いたくないときは、`Read(...)` の deny と `sandbox.allowUnsandboxedCommands` を `~/.claude/settings.json` に、`sandbox` の残りの 2 つをプロジェクトのフォルダの `.claude/settings.local.json`（または `.claude/settings.json`）に |

プロジェクトの settings は、そのプロジェクトで起動したセッションにだけ効きます。プラグインが有効なのに必須の設定がないプロジェクトでは、スキルは最初の確かめで止まります。ただし、スキルを使わずに頼めば、Claude は受取用フォルダを読めます（[制限](#limitations)）。

<a name="install-every-project"></a>

### すべてのプロジェクトで使う

1. 受取用フォルダを作ります。

   ```sh
   mkdir -p ~/workbook-intake
   ```

2. マーケットプレイスを足し、プラグインを入れます。

   ```sh
   claude plugin marketplace add kado-ta/workbook-intake
   claude plugin install workbook-intake@workbook-intake
   ```

3. [必須の設定](#required-settings)を `~/.claude/settings.json` に足します。
4. Claude Code を、新しいセッションで起動し直します（`--continue` や `--resume` で前の会話を続けないでください）。受取用フォルダにファイルを置く前に、`/workbook-intake:analyze` を始め、スキルがファイルの名前を尋ねるところまで進むことを確かめます。そこまで進めば、スキルの最初の確かめ（sandbox が Bash による受取用フォルダの読み取りを拒否すること、`Read(...)` の deny があること、フックが動いていること）が通っています。あわせて、ツールの出力を開いて、次の 3 つを自分の目で確かめます。`doctor.sh` が `ok intake_dir_protected` を出していること、Read が "denied by your permission settings" で拒否されていること、`xlide_doctor` が `workbook-intake: wrong_caller` で拒否されていること。名前は答えずに、そこでやめてください。受取用フォルダが、macOS のプライバシーの保護がかかる場所（書類のフォルダなど）の下にあるときは、ここまで進んでも、[必須の設定](#required-settings)の `denyRead` がそのフォルダに当たっていることの確かめにはなりません（[トラブルシューティング](#troubleshooting)の `doctor.sh` の項目）。settings で確かめてください。ターミナルのアプリにそのフォルダへのアクセスを許すかを聞く画面が出たら、確かめるまで許可しないでください。続けて `/sandbox` を開き、Overrides のタブで、今の値が "Strict sandbox mode" であることを確かめます。[必須の設定](#required-settings)の `allowUnsandboxedCommands: false` は、スキルの確かめでは見つからないためです。今の値は、タブを開いた直後にカーソルが当たっている選択肢です（上位の設定で固定されているときは、"Current setting" の行に出ます）。"Strict sandbox mode" という選択肢は `allowUnsandboxedCommands` が `true` のときも出るので、出ているだけでは確かめになりません（Claude Code 2.1.332 の本体で確かめました）。見るだけにして、Enter を押さずに閉じてください（タブで選ぶと、そのプロジェクトの `.claude/settings.local.json` に保存されます）。途中で `xlide_doctor` の許可の確認が出たら「いいえ」を選び、sandbox の外でコマンドを動かす許可を求められたら許可しないでください（[使い方](#usage)）。スキルが止まったときは、[トラブルシューティング](#troubleshooting)を見てください。settings を変えたとき（[推奨の設定](#recommended-settings)を足したときを含む）も、起動し直してこの確かめをやり直します。起動したときに settings のエラーか警告が出たら、そのまま続けず、直してから確かめ直します（エラーのファイルは読み込まれず、その中の拒否はどれも効きません。警告のときは、書き間違えた deny の規則などの、その値だけが捨てられます。[settings](https://code.claude.com/docs/en/settings.md)）。

<a name="install-one-project"></a>

### 1 つのプロジェクトで使う

1. 受取用フォルダを作ります。

   ```sh
   mkdir -p ~/workbook-intake
   ```

2. プロジェクトのフォルダで、マーケットプレイスを足し、`--scope local` を付けてプラグインを入れます。

   ```sh
   cd <使うプロジェクト>
   claude plugin marketplace add kado-ta/workbook-intake
   claude plugin install workbook-intake@workbook-intake --scope local
   ```

3. [必須の設定](#required-settings)を `~/.claude/settings.json` に足します（勧める書き方です。ほかのプロジェクトのセッションからも、受取用フォルダを読みにくくなります。その代わり、すべてのプロジェクトの Bash が sandbox の中で動きます）。すべてのプロジェクトで sandbox を使いたくないときは、`Read(...)` の deny と `sandbox.allowUnsandboxedCommands` だけを `~/.claude/settings.json` に足し、`sandbox` の残りの 2 つ（`enabled` と `denyRead`）は、そのプロジェクトのフォルダの `.claude/settings.local.json`（または `.claude/settings.json`）に足します（[インストール](#install)の冒頭を見てください）。プロジェクトの 2 つのファイルの違いは、共有されるかどうかです。`.claude/settings.local.json` は自分だけのものです（手で作ったときは `.gitignore` に足してください）。`.claude/settings.json` はコミットすると、そのプロジェクトで作業する全員に効きます。そのプロジェクトの `.claude/settings.json` が `sandbox.enabled: false` にしているときは、ユーザー設定の `true` より、そちらが優先されます。そのときは、`.claude/settings.local.json` にも `"sandbox": {"enabled": true}` を書きます（local は project より優先されます）。前の README のとおり、必須の設定を `.claude/settings.local.json` に書いていたときは、ユーザー設定に移した後も、そこの `enabled` は残してください。
4. そのプロジェクトで Claude Code を起動し直し、[すべてのプロジェクトで使う](#install-every-project)の手順 4 と同じ確かめを、そのプロジェクトで行います。

<a name="pin"></a>

### 確かめたコミットに固定する（推奨）

手順 2 の `claude plugin marketplace add` の代わりに、マーケットプレイスを確かめたコミットに固定し、自動更新を切ったままにします。`~/.claude/settings.json` で、`ref` に 40 文字のコミット SHA を書きます（マーケットプレイスのソースは `ref` に SHA を書けます。Claude Code 2.1.324 以上）。

```json
{
  "extraKnownMarketplaces": {
    "workbook-intake": {
      "source": {
        "source": "github",
        "repo": "kado-ta/workbook-intake",
        "ref": "<確かめたコミットの SHA（40 文字）>"
      },
      "autoUpdate": false
    }
  }
}
```

そのあと、選んだ方法の `claude plugin install` のコマンドを実行します。書き方は[公式ドキュメント](https://code.claude.com/docs/en/plugins/marketplace-reference.md#marketplace-sources)を見てください。

<a name="pin-update"></a>

### 固定を新しいコミットに動かす

Claude Code 2.1.332 で確かめた手順です（[試験の記録](docs/work/20261128_dotfiles-pr161-followup/research-plugin-update.md)）。試したのは、`--scope local` で入れた 1 つのプロジェクトの更新です。user スコープと、同じ版を複数のプロジェクトに入れた場合は試していません。settings の `ref` を変えると、Claude Code が取り直すまでのあいだ、マーケットプレイスは `claude plugin marketplace list` から消え、`claude plugin marketplace update` も `claude plugin update` も `not found` で失敗します。

1. 版（`.claude-plugin/plugin.json` の `version`）を上げたリリースを選び、そのタグ（`v<版>`）が指すコミットの SHA を、次のコマンドで引きます。GitHub の [Releases](https://github.com/kado-ta/workbook-intake/releases) の本文の `Commit:` と同じであることも確かめます（本文は公開した後も書き換えられますが、タグは変えられません）。今の SHA からそのコミットまでの差分を読みます。版が同じコミットに `ref` を動かしても、更新されません（[公式ドキュメント](https://code.claude.com/docs/en/plugins/host-marketplace.md)）。

   ```sh
   git ls-remote https://github.com/kado-ta/workbook-intake 'refs/tags/v<版>^{}'
   ```

2. 動いている Claude Code のセッションをすべて閉じてから、`~/.claude/settings.json` の `ref` を、そのコミットの SHA（40 文字）にします。
3. 空のフォルダ（そのフォルダにも、親のフォルダにも `.mcp.json` がないもの。Claude Code は親のフォルダの `.mcp.json` も読みます）で Claude Code を対話で起動し、メッセージを 1 つ送ってから、開いたままにします。プラグインを user スコープで入れているときは、そのフォルダでもプラグインが読み込まれますが、それで構いません。この手順のためにプラグインを外さないでください（最後の場所から外すと、確認の記録が消えます）。セッションが始まった後に、Claude Code が裏で、宣言した `ref` に取り直します。通常のターミナルで `claude plugin marketplace list` を実行し、`workbook-intake` が新しい SHA で出るまで待ちます（試したときは、メッセージを送ってから 1 分以上開いておくと出ました。すぐに閉じたときは出ませんでした）。このあいだ、このマーケットプレイスから入れたプラグインとそのフックが、どのプロジェクトでも読み込まれないことがあります（[公式ドキュメント](https://code.claude.com/docs/en/plugins/troubleshooting.md)の "added but ignored"。確かめていません）。手順 5 が終わるまで、ほかのセッションを起動せず、解析もしないでください。新しい SHA で出ないときは、`ref` を前の SHA に戻し、同じように起動し直して、前の SHA で出ることを確かめます。前の SHA でも出ないときは、プラグインは読み込まれないままです（読めない側に倒れます）。解析をせずに、そのままにしてください。`claude plugin marketplace remove` は使わないでください。そこから入れたプラグインを外し、確認の記録も消します。`claude plugin marketplace add` も要りません。ユーザー設定の宣言と違う取得元（`ref` の違いを含む）の add は、拒否されます（[troubleshooting](https://code.claude.com/docs/en/plugins/troubleshooting.md) の "Cannot add marketplace"）。
4. プラグインを入れた場所ごとに更新します。`local` スコープのときは、入れたプロジェクトごとに、そのフォルダで実行します。新しい版は、起動し直したセッションから効きます。失敗した場所があれば（手順 5 で分かります）、その場所でこの手順をやり直します。

   ```sh
   claude plugin update workbook-intake@workbook-intake --scope <入れたスコープ>
   ```

5. 入れたすべての記録で、`gitCommitSha` が手順 2 で設定した SHA と一致し、`version` が新しい版であることを確かめます。

   ```sh
   jq '.plugins["workbook-intake@workbook-intake"]' ~/.claude/plugins/installed_plugins.json
   ```

   git の worktree（`git worktree add` や `claude -w` で作る、同じリポジトリの別の作業フォルダ）で `--scope local` で入れた記録は、手順 4 で更新されず、前の版のまま残ることがあります。2026-12-18 に作者が Claude Code 2.1.351 で試したとき、固定を 0.1.2 に動かした後も、1 つの worktree の記録が 0.1.1 のまま残りました。その worktree のフォルダで手順 4 のコマンドを実行すると、Claude Code は、プラグインがすでに最新の版の 0.1.2 だと表示し、記録を変えませんでした。このとき、リポジトリの本体のフォルダ（`git worktree list` の 1 行目のフォルダ）の記録は 0.1.2 でした。その worktree で新しいセッションを起動すると、プラグインの 0.1.2 のキャッシュの `.in_use` フォルダに印が 1 つ増え、0.1.1 のキャッシュの `.in_use` フォルダは空のままでした。作者は、起動の時刻から、この印を付けたプロセスをそのセッションだと推測しました。印を付けたプロセスの作業フォルダは、確かめていません。そのため、そのセッションが 0.1.2 を使ったことは推測です。worktree で起動したセッションが、どの記録の版を使うかも、確かめていません。本体のフォルダの記録が新しい版になっていれば、`projectPath`（入れたプロジェクトのフォルダ）が worktree のフォルダになっている記録は、手順 5 の確かめから外してかまいません。本体のフォルダに記録がないときの動きは、確かめていません。`installed_plugins.json` を手で編集しないでください。worktree のフォルダで `claude plugin uninstall` を実行しないでください。そこで実行した手順 4 のコマンドは、worktree の記録の版ではなく、本体のフォルダの記録と同じ 0.1.2 を表示しました。そのため、そこで実行した `claude plugin uninstall` も、本体のフォルダの記録を対象にするおそれがあります。どちらの記録を対象にするかは、確かめていません。

<a name="required-settings"></a>

### 必須の設定

settings のファイル（勧めるのは `~/.claude/settings.json`。[インストール](#install)を見てください）に、両方を足します。今の settings に足してください（置き換えないでください）。sandbox は既定で無効なので、`"enabled": true` も必須に含まれます。Claude の Bash と Read ツールが、受取用フォルダを読めなくなります。xlide とフックは sandbox の外で動くので、読めます。probe では `denyRead` だけだと Read ツールが読めたので、両方が要ります。sandbox が Bash による受取用フォルダの読み取りを拒否しないと、スキルは止まります。

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {
      "denyRead": ["~/workbook-intake"]
    }
  },
  "permissions": {
    "deny": ["Read(~/workbook-intake/**)"]
  }
}
```

`allowUnsandboxedCommands: false` は、sandbox の中で失敗したコマンドを、Claude が sandbox の外でやり直せないようにします。既定の `true` のままだと、そのやり直しは、Bash の allow の規則（例: `Bash(python3 *)`）に当たるとき、`bypassPermissions` のモードのとき、auto mode の分類器が通したときに、確認なしに sandbox の外で動きます。`Bash(dangerouslyDisableSandbox:true)` の ask の規則があれば、allow の規則に当たっても、auto mode や `bypassPermissions` のモードでも、確認が出ます（[sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "The unsandboxed retry escape hatch"）。スクリプトの中でファイルを開くコマンドは、`Read(...)` の deny では止まりません。ユーザー設定の `false` は、プロジェクトの settings の `true` より優先されます（Claude Code 2.1.285 以降。[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `sandbox.allowUnsandboxedCommands`）。`~/.claude/settings.json` に書くと、すべてのプロジェクトで、このやり直しができなくなります。この設定があっても、`excludedCommands` に当たるコマンドは sandbox の外で動きます（[制限](#limitations)）。スキルの最初の確かめは、この設定を確かめられません。前の README のとおりに設定した人は（前の README では推奨の設定でした）、`allowUnsandboxedCommands: false` を足し、Claude Code を起動し直して、[インストールの最後の確かめ](#install-every-project)をやり直してください。

<a name="recommended-settings"></a>

### 推奨の設定

- `"sandbox": {"failIfUnavailable": true}`: ドキュメントによると、`sandbox.enabled` が `true` なのに、プラットフォームが対応していないか、起動のときの依存の確かめに失敗して sandbox を始められないとき、Claude Code は sandbox なしで動かさずに、起動を止めます。その確かめを通った後に初期化に失敗したときは、セッションは続き、sandbox の中で動かすコマンドを拒否します（[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `sandbox.failIfUnavailable`）。
- `"sandbox": {"filesystem": {"denyWrite": ["~/workbook-intake"]}}`: sandbox の中のコマンドが、このフォルダに書けないようにします（`~` で起動したセッションで効きます）。
- `"permissions": {"deny": ["Edit(~/workbook-intake/**)"]}`: Claude の組み込みのファイル編集ツール（Edit・Write・NotebookEdit）に、このフォルダを書き換えさせないようにします。Bash は `denyWrite` が止め、MCP サーバーはどちらの規則も受けません。ドキュメントによると、必須の設定の `Read(...)` の deny は、同じパスへの Edit・Write ツールの書き込みも止めますが、NotebookEdit は止めません。
- uv の場所（`~/.cache/uv` と `~/.local/share/uv`）の `denyWrite` と `Edit(...)` の deny: xlide は、uv のキャッシュ（`~/.cache/uv`）にあるコードと、uv が入れる Python とツール（`~/.local/share/uv` の下）を、sandbox の外で、あなたの権限で動かします。`~` で起動したセッションでは、sandbox の中のコマンドと Edit・Write ツールがここに書けるので、両方で止めます。場所は `uv cache dir`、`uv python dir`、`uv tool dir` で確かめ、違えば（`UV_CACHE_DIR` などで変えられます）その場所に合わせてください。`UV_CACHE_DIR`・`UV_PYTHON_INSTALL_DIR`・`UV_TOOL_DIR` は、sandbox から書ける場所（作業ディレクトリや `$TMPDIR`）に向けないでください。settings の `env` で向けると、プラグインの xlide にも届きます。

必須の設定と合わせると、次のようになります。今の settings に足すときは、キーを重ねないでください。同じキー（`sandbox` や `permissions`）を 2 回書くと、後のものだけが効き、エラーにはなりません。足したら Claude Code を起動し直し、[インストールの最後の確かめ](#install-every-project)をやり直します。

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "failIfUnavailable": true,
    "filesystem": {
      "denyRead": ["~/workbook-intake"],
      "denyWrite": ["~/workbook-intake", "~/.cache/uv", "~/.local/share/uv"]
    }
  },
  "permissions": {
    "deny": [
      "Read(~/workbook-intake/**)",
      "Edit(~/workbook-intake/**)",
      "Edit(~/.cache/uv/**)",
      "Edit(~/.local/share/uv/**)"
    ]
  }
}
```

`Read(...)` の deny と `allowUnsandboxedCommands` だけをユーザー設定に置く分け方（[インストール](#install)の冒頭）では、`sandbox` の中のほかのキーを使うプロジェクトの settings の `sandbox` に、`permissions.deny` の規則を `~/.claude/settings.json` に足します。そのとき、ほかのプロジェクトの Bash は sandbox の外で動くので、uv の場所の `denyWrite` は効きません（そこでは、Bash のコマンドは通常の権限の確認だけを通ります）。

`failIfUnavailable` の書き方は、動かして確かめた例ではなく、ドキュメントにあるキー名から書いたものです。`denyWrite` と `Edit(...)` の deny は、2026-11-28 の試験の settings でも使いました（[試験の記録](docs/work/20261128_dotfiles-pr161-followup/research-path-escape.md)。それらの効果だけは切り分けていません）。これらのキーは、[settings の一覧](https://code.claude.com/docs/en/settings-reference.md)（`sandbox.filesystem.denyRead`・`sandbox.filesystem.denyWrite`・`sandbox.failIfUnavailable`・`sandbox.allowUnsandboxedCommands`）と[sandboxing](https://code.claude.com/docs/en/sandboxing.md)にあります。

<a name="another-folder"></a>

### 別の受取用フォルダを使う

別のフォルダを使うときは、Claude Code を起動する環境で `WORKBOOK_INTAKE_DIR` を設定し、[必須の設定](#required-settings)にある 2 つの拒否（`sandbox.filesystem.denyRead` と、`permissions.deny` の `Read(...)` の規則）も、同じフォルダに変えます。この 2 つは、絶対パスの書き方が違います。`sandbox.filesystem.denyRead` は `/abs/path` と書きますが、`Read(...)` の権限の規則は先頭に斜線を 2 つ付けて `Read(//abs/path/**)` と書きます（斜線が 1 つだと、設定ファイルの場所からの相対になります）。ホームフォルダの下なら、どちらも `~/...` と書けます。フォルダのパスに `:` は使えません。xlide が複数のフォルダに分けてしまうため、フックは `intake_dir_invalid` で拒否します。

たとえば `~/received` を使うときは、次のようにします。拒否を変えてから、Claude Code を起動します。

1. 新しい空のフォルダを作ります（`-p` を付けないので、既にあれば失敗します。既にあるフォルダを使うときは、中身を確かめてからにします）。

   ```sh
   mkdir ~/received
   ```

2. 必須の設定を書いたファイル（勧めるのは `~/.claude/settings.json`）で、2 つの拒否をそのフォルダに変えます。`Read(...)` の deny と `allowUnsandboxedCommands` をユーザー設定に、`sandbox` の残りをプロジェクトの settings に分けて置いたとき（[インストール](#install)の冒頭）は、それぞれを置いたファイルで変えます。両方をプロジェクトの settings で変えると、ほかのプロジェクトのセッションの Read ツールには、新しいフォルダの拒否が効きません。[推奨の設定](#recommended-settings)の、受取用フォルダの `denyWrite` と `Edit(...)` の deny を使っていれば、それも同じフォルダに変えます。ほかのキーはそのまま残します。変えた後の必須の設定は、次のとおりです。

   ```json
   {
     "sandbox": {
       "enabled": true,
       "allowUnsandboxedCommands": false,
       "filesystem": {
         "denyRead": ["~/received"]
       }
     },
     "permissions": {
       "deny": ["Read(~/received/**)"]
     }
   }
   ```

3. Claude Code を起動するシェルで変数を設定してから起動します（毎回使うなら、`export` の行を `~/.zshrc` などに書きます）。フック、xlide、`doctor.sh` は、どれも起動したときのこの変数を見ます。起動したら、[インストールの最後の確かめ](#install-every-project)を行ってから、ファイルを置きます。

   ```sh
   export WORKBOOK_INTAKE_DIR=~/received
   claude
   ```

すでに使っているフォルダから移るときは、拒否を置き換えずに、下の「フォルダを変えるとき」の順で行います。

1 つのプロジェクトで使うときは、手順 3 のシェルの `export` の代わりに、そのプロジェクトの `.claude/settings.local.json` の `env` に書けます（`env` がすでにあれば、その中に足します）。シェルの `export` は、そのシェルから起動したすべてのセッションに効き、ほかのプロジェクトの MCP の定義の `${WORKBOOK_INTAKE_DIR}` にも届きます。プラグインを user スコープで入れているときにこうすると、そのプロジェクトでは `~/received` を、ほかのプロジェクトでは既定の `~/workbook-intake` を使うことになります。どちらのフォルダの拒否も、`~/.claude/settings.json` に置いてください。

```json
{
  "env": {
    "WORKBOOK_INTAKE_DIR": "~/received"
  }
}
```

プロジェクトの `env` がユーザー設定より優先され、Bash・フック・プロジェクトの `.mcp.json`・プラグインの MCP の定義に届くことは、作者の環境で確かめました（Claude Code 2.1.332）。ドキュメントには書かれていないので、版によって変わるかもしれません。ほかの Claude Code のセッションを閉じてから起動し（ほかのセッションの xlide も出るため）、通常のターミナルで `pgrep -fl 'xlide-mcp.*--read-only'` を実行して、`--root` がそのフォルダになっていることを確かめてください。届かないときは、xlide とフックが別のフォルダを見るので、読み取りは失敗する見込みです（読めない側に倒れます）。`~` は Claude Code が展開しませんが、フックと `doctor.sh` は自分で展開し、xlide には既定値と同じ形で渡ります。

フォルダを変えるときは、ファイルのあるフォルダがいつも守られているように、次の順で行います。

1. 新しいフォルダの拒否を、古いフォルダの拒否と同じファイルに足します。推奨の設定の拒否（`denyWrite` と `Edit(...)` の deny）を使っていれば、それも足します。古いフォルダの拒否は残します。
2. `WORKBOOK_INTAKE_DIR` を新しいフォルダに変えて Claude Code を起動し直し、新しいフォルダで[インストールの最後の確かめ](#install-every-project)（スキルがファイルの名前を尋ねるところまで進むことと、`/sandbox` の今の値）が通ってから、ファイルを移します。拒否が効く前に移すと、そのあいだ守られません。
3. 古いフォルダが空になり、ほかのプロジェクトも使わなくなってから、古いフォルダの拒否を外します。先に外すと、残ったファイルが守られなくなります。

<a name="project-xlide"></a>

### プロジェクトの xlide

xlide-mcp を同じ `uvx` のコマンドで動かすサーバーが、ほかにも定義されていると、使われるのは片方だけで、プラグインのものは重複として外されます（`/mcp` に `plugin:workbook-intake:xlide` が出ません）。重複かどうかは、サーバーの名前ではなくコマンドで決まります（[mcp](https://code.claude.com/docs/en/mcp.md) の "Scope hierarchy and precedence"）。直し方は、そのサーバーのスコープで違います（2026-11-30、Claude Code 2.1.332 で、名前の違うサーバーで確かめました）。

- project（プロジェクトの `.mcp.json`。親のフォルダのものも読まれます）: settings の `disabledMcpjsonServers` に、そのサーバーの名前を書きます（例: `"disabledMcpjsonServers": ["xlide"]`）。断ったサーバーは `/mcp` に出なくなり、プラグインのものが戻ります。
- local と user（`~/.claude.json`。`claude mcp add` などで足したもの）: `disabledMcpjsonServers` は効きません。`/mcp` で切っても（Disable in this project）、プラグインのものは外れたままです。`claude mcp remove <名前> --scope <local か user>` で消します（local は、そのプロジェクトのフォルダで実行します）。消す前に、そのサーバーの `command` と `args` が、プラグインの [`mcp/xlide.json`](mcp/xlide.json) と版の指定まで同じかを、[トラブルシューティング](#troubleshooting)の手順 5 のとおり `${...}` を置き換えた後の値で確かめます（違えば、重複ではない見込みで、消しても直りません）。消す前にその定義を控えておけば、消してもプラグインのものが戻らないときに、`claude mcp add-json <名前> '<JSON>' --scope <スコープ>` で戻せます。user スコープのサーバーを消すと、すべてのプロジェクトから消えます。user スコープは確かめていません。local と同じになるのは、ドキュメントからの見込みです。

プラグインが有効な範囲では、サブエージェント（アナリスト）以外からの xlide の呼び出しは、名前によらず、ほかの xlide サーバーへの呼び出しを含めて、フックがすべて拒否します。

<a name="uninstall"></a>

### プラグインを外す

ほかの場所（別のプロジェクトや user スコープ）にもプラグインを入れたまま 1 か所だけ外すときは、手順 2 だけを行い、そのプロジェクトの `env` に足した `WORKBOOK_INTAKE_DIR` だけを消します。`disabledMcpjsonServers` の項目は残します。そのプロジェクトに[プロジェクトの xlide](#project-xlide)があると、項目を消した時点で、フックのないそのサーバーが、ほかの場所が使っている受取用フォルダを読めるようになるためです（ユーザー設定の拒否は MCP サーバーには効きません）。`claude mcp remove` で消したサーバーも、同じ理由で、ほかの場所が受取用フォルダを使っているあいだは足し直さないでください。受取用フォルダとユーザー設定の拒否も、ほかの場所が使っています。最後の 1 か所を外すときは、次の手順をすべて行います。

1. Claude Code のセッションをすべて閉じてから、受取用フォルダ（ほかのフォルダも使っていたなら、そのすべて）を空にします。残すブックは、Claude Code を起動するフォルダとその下ではない場所に移します（フォルダの外のファイルは守られず、そこで起動したセッションは確認なしに読めます。[利用上の注意](#notes)の 7）。この後の手順でフックや拒否が外れても、守るファイルが残らないようにするためです。[プロジェクトの xlide](#project-xlide)は sandbox の外で動くので、それを無効にする設定を消した時点で、拒否が残っていてもフォルダのファイルを読めます。
2. 入れたスコープを付けて外します。`--scope` を省くと `user` が対象になります（[plugin uninstall](https://code.claude.com/docs/en/plugins/cli-reference.md#plugin-uninstall)）。`local` スコープのときは、そのプロジェクトのフォルダで実行します。最後に入れていた場所から外すと、確認の記録も消えます（[利用上の注意](#notes)の 6）。残すときは `--keep-data` を付けます。

   ```sh
   claude plugin uninstall workbook-intake@workbook-intake --scope <入れたスコープ>
   ```

3. プラグインのために自分で足した設定のうち、`WORKBOOK_INTAKE_DIR`（シェルか `env`）と、[プロジェクトの xlide](#project-xlide)のために足した `disabledMcpjsonServers` の項目を消します。
4. [必須の設定](#required-settings)と[推奨の設定](#recommended-settings)のうち、受取用フォルダの拒否を、使っていたすべてのフォルダの分、消します。uv の場所の拒否、`sandbox` の有効化、`allowUnsandboxedCommands`、`failIfUnavailable` は、ほかの目的でも使っていれば残し、使っていなければ消します。マーケットプレイスの宣言（`extraKnownMarketplaces` の `workbook-intake`）も残るので、要らなければ消します。

<a name="usage"></a>

## 使い方

1. [インストールの最後の確かめ](#install-every-project)（スキルがファイルの名前を尋ねるところまで進むことと、`/sandbox` の今の値）が通ってから、ファイルを受取用フォルダに置きます（`.xlsx`・`.xlsm`・`.xlam`・`.xlsb`。100 MiB まで）。テンプレート（`.xltx`・`.xltm`）は、xlide が読めないため受け付けません。Excel で `.xlsx` か `.xlsm` に保存し直してから置いてください。
2. ファイルの名前を示して、解析を頼みます。例: 「`sales.xlsx` を /workbook-intake:analyze で解析して」。Claude はフォルダの中を一覧できないので、名前を示してください。
3. スキルが、固定の質問を出します。入力の確認と、検査に警告があるときだけの、警告の確認です。「確認した」「続ける」を選ぶと、フックが記録します。記録が効くのは、このセッションと、そのファイルの同じ中身だけです。
4. 読み取り専用のサブエージェント `workbook-intake:excel-analyst` が、xlide でブックを読み、要約を返します。

スキルは始まるとき（手順 2 で、何かを尋ねる前に）、まず受取用フォルダの中の存在しないファイル名（`workbook-intake-read-check.xlsx`）を Read で 1 回呼び、Claude Code が権限の設定を理由に拒否したときだけ進みます（`Read(...)` の deny が設定されていることの確かめです）。そのあと、メインの会話から `xlide_doctor` を 1 回呼び、フックが動いていることを確かめます。フックはこの呼び出しを `workbook-intake: wrong_caller` で拒否します。この拒否は正常です。`xlide_doctor` の許可の確認が出たときは、フックが動いていません。「いいえ」を選んでください（許可する選択肢や、今後確認しない選択肢は選ばないでください）。この拒否のほかの結果（結果が返った、許可しなかった、ほかの理由で拒否された）では、スキルは止まります（[トラブルシューティング](#troubleshooting) を見てください）。同じところで、Agent ツールに `name` か `team_name` の引数があるときも、スキルは止まります（エージェントのチームが有効です）。

Google スプレッドシートは直接読みません。`.xlsx` でダウンロードして受取用フォルダに置いてください（Apps Script は含まれず、Google 独自の関数は Excel と同じには動かないことがあります）。claude.ai の Google Sheets のコネクタは、このプラグインの守りの外です。

<a name="checks"></a>

## 入力ファイルチェック

入力ファイルチェック（以下、検査）は、Seatbelt の中で動く Python のスクリプトです。出すのは固定のコードだけで、ファイル由来の文字列は出しません。

不合格のコード（ファイルは読まれません）:

| コード | 意味 |
| --- | --- |
| `unsupported_extension` | 対象の拡張子ではない |
| `file_too_large` | 100 MiB を超える |
| `encrypted` | 暗号化されている |
| `not_zip` | zip として開けない、または読み手によって読み方が変わりうる zip の形（注釈、前置きのデータ、エントリの隙間や重なり、ZIP64、中央ディレクトリと食い違うローカルヘッダー、Unicode Path の extra、フラグの 5・6 ビット、長さや CRC が中央ディレクトリと違う部品のデータ）。または、Power Query の部品の中の zip が壊れている（Base64 の文字の外の文字がある、パディングの位置が違う、復号できない長さである、または節や部品の長さが食い違う） |
| `too_many_parts` | 外側のパッケージの部品が 10,000 を超える。Power Query の部品の中の zip には部品の数の上限はなく、展開の合計と圧縮率の上限で大きさを抑える |
| `unsafe_part_name` | 部品名に `..`・絶対パス・`\`・ドライブ名（`C:` など）・NUL・空のセグメント・`.` のセグメント・中身のあるディレクトリ名がある、文字コードの印と合わない名前がある、または大文字小文字だけが違う名前が重なる |
| `uncompressed_too_large` | 展開の合計が 256 MiB を超える（Power Query の部品の中の zip を含む）。または、名前が `customXml/item*.xml` の部品（`item1.xml`・`itemProps1.xml` など）が 32 MiB を超える |
| `compression_ratio_too_high` | 1 つの部品（Power Query の部品の中の zip の部品を含む）が 100 倍を超えて圧縮されている。100 KiB 以下の部品には、この上限を使わない |
| `xml_dtd` | 部品に `<!DOCTYPE` か `<!ENTITY` がある。XML に限らずすべての部品を探し、Power Query の部品の中身（中の zip の部品とメタデータ）も探すので、SVG の画像や、HTML を書き出すマクロでも出ることがある |

警告のコード（確認してから続けます）:

| コード | 意味 |
| --- | --- |
| `vba_project` | VBA のプロジェクトがある |
| `external_link` | 外部のブックへのリンクがある |
| `data_connection` | データ接続がある |
| `external_relationship` | ファイルの外を指す関係がある |
| `power_query` | どれかの部品に `DataMashup` の印がある（Power Query の意味）。クエリの中の文字列（M のコード、クエリ名、説明）は確かめない |
| `embedded_object` | 埋め込みのオブジェクトがある |
| `activex` | ActiveX がある |
| `hidden_sheet` | 非表示のシートがある |
| `very_hidden_sheet` | `veryHidden` のシートがある |
| `invisible_characters` | 文字列に、ゼロ幅・向きの制御・タグの文字がある |
| `instruction_like_text` | AI への指示らしい文言がある |
| `very_long_string` | 10,000 文字を超える文字列がある（Power Query のブックでも出ることがある。クエリが 1 本の長い符号化された文字列として保存されるため） |
| `strings_not_checked` | 確かめきれなかった部品がある。その部品の文字列・シートの状態・関係は分からない: `.xlsb`（二進）、大きすぎる XML、検査が読めない XML、1 つの要素に同じローカル名の属性が 2 つある、256 段より深い入れ子、バイトオーダーマークがなく先頭 2 バイトに NUL がある部品、段落の中の入れ子になったテキストの塊、xlide の読み手と XML の構文の読み方が違う部品（`<!-->` で始まるコメントなど） |

検査の状態: `pass`、`fail`、`error`（語彙の外の出力や、想定外の結果）、`timeout`（20 秒超）、`sandbox_missing`（`sandbox-exec` がない）。

<a name="limitations"></a>

## 制限

- 文字列の検査は見逃すことがあり、誤検知もあります。ウイルス対策ではありません。ウイルス対策は、使う人の端末のものに任せてください。
- 検査のあと、読むまでにファイルが差し替えられることがあります。受取用フォルダは sandbox の書き込みの範囲の外ですが、sandbox の外のもの（人や、ほかのアプリ）は差し替えられます。`denyWrite` を使ってください。
- 推奨設定がない環境では、スキルを通らない使い方（ほかのスキルや、Bash で読むよう直接頼むこと）で、受取用フォルダを読めます。`doctor.sh` はスキルの中でしか動きません。
- プロジェクトの settings（クローンしたリポジトリのコミット済みの `.claude/settings.json` を含む）は、ユーザー設定より優先されます。そこで `sandbox.enabled: false` にして sandbox を切ったり、`sandbox.excludedCommands` で一部のコマンドを sandbox の外で動かしたりすると、そのプロジェクトでは、それらのコマンドから受取用フォルダを読めます。`Read(...)` の deny はどの範囲でも合算されるので、Read ツールと、パスを名前で指すファイル操作のコマンド（`cat` など）は止まり続けます（ただし、managed settings の `allowManagedPermissionRulesOnly: true` があると、ほかの範囲の deny は使われません。そのときは、スキルの Read の確かめで止まります。[settings-reference](https://code.claude.com/docs/en/settings-reference.md)）。sandbox を切る設定は、スキルの最初の確かめ（`doctor.sh`）で見つかりますが、`excludedCommands` は見つかりません。リポジトリの settings（`.claude/settings.json` と `.claude/settings.local.json`）のこれらの値を無視させるには、sandbox を admin-required にします（managed settings か `--settings` で `allowUnsandboxedCommands: false`。[sandboxing](https://code.claude.com/docs/en/sandboxing.md)）。ユーザー設定の `allowUnsandboxedCommands: false` では、admin-required になりません。admin-required にする設定は、sandbox を有効にはしません。admin-required の間も、リポジトリの `sandbox.enabled: false` が無視されるのは、`~/.claude/settings.json` で `sandbox.enabled: true` にしているときだけです。
- `sandbox.excludedCommands` に当たるコマンドは、`allowUnsandboxedCommands: false` があっても、sandbox の外で動きます。読み取り専用のコマンドと、allow の規則に当たるコマンドは確認なしに動きます。auto mode では分類器が通せば、`bypassPermissions` のモードでは ask の規則に当たらない限り、どれも確認なしに動きます（[sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "Run commands outside the sandbox with `excludedCommands`"）。自分の settings の `excludedCommands` にも、ほかのプログラムを動かすコマンドや、ファイルを開けるコマンド（`python3`・`uv`・`node`・`docker` など）を入れないでください。sandbox の中で動かないそれらのコマンドは、通常のターミナルで動かします。
- sandbox が起動できないとき、`failIfUnavailable: true` がないと、Claude Code は sandbox なしでコマンドを動かします（[sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "Turn off the retry with strict sandbox mode"）。スキルは最初の確かめで止まりますが、スキルを通らない Bash は受取用フォルダを読めます。[推奨の設定](#recommended-settings)の `failIfUnavailable` を使ってください。
- ほかの MCP サーバーやフック（ほかのプラグインのものを含む）は sandbox の外で動き、どちらの拒否も受けません。ファイルを読めるものを、受取用フォルダに向けないでください。mod も、自分のコードは sandbox の外で動きます（[sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "What runs outside the sandbox"）。mod が自分で行うツールの呼び出しも、権限の規則で止まるとは限りません（[permissions](https://code.claude.com/docs/en/permissions.md) の "Precedence among rules, hooks, and mods"）。確かめていない mod を入れないでください。
- `disableAllHooks` は、どのスコープの設定（リポジトリの `.claude/settings.json` を含む）でも、このプラグインのフックを止められます。効くのは、設定の優先順位を当てた後の値です（プロジェクトの `false` は、ユーザー設定の `true` より優先されます。[hooks](https://code.claude.com/docs/en/hooks.md) の "Disable or remove hooks"）。管理設定以外の settings のときは、管理設定のフック、Agent SDK のフック、管理設定の `enabledPlugins` で強制したプラグインのフックは止まりません（[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `disableAllHooks`）。管理設定の `allowManagedHooksOnly` も、強制したプラグインのものを除いて、自分で入れたプラグインのフックを止めます。そのときも、プラグインの xlide のサーバーは読み込まれます。止まると、メインの会話から xlide を呼べ、入力の確認も検査も効きません。止まっている環境では使わないでください。
- 利用者が入れた mod（コードでフックを登録するプラグイン）のうち、ツールの呼び出しを承認するもの（`tool.check` で `allow` を返すもの）は、組み込みの guard が読み込まれない環境で、このプラグインのフックの拒否を上書きできます。deny の規則が拒否する呼び出しの一部も通せます（どれかはドキュメントに書かれていません）。guard が既定で読み込まれるのは、managed settings か `managed-mcp.json` があるとき、または Team か Enterprise のプランの `/login` で動くときです。どれもない環境（個人のプランのログイン、API キー、長期の `CLAUDE_CODE_OAUTH_TOKEN` など）では読み込まれません（[permissions](https://code.claude.com/docs/en/permissions.md) の "Precedence among rules, hooks, and mods"）。guard が読み込まれても、組織の mod は上書きでき、管理者は managed settings で guard を外したり、利用者の mod に上書きを許したりできます（[mod の管理](https://code.claude.com/docs/en/plugins/mods/admin.md)）。ツールの呼び出しを承認する mod を入れないでください。スキルの最初の確かめで分かるのは、メインの会話からの `xlide_doctor` の拒否を上書きする mod だけです。ほかの呼び出しだけを承認する mod は見分けられません。
- 検査は、Command Line Tools の Python 3.9.6 と、その expat 2.2.8 で動きます。Seatbelt は、乗っ取られた検査の書き込み・通信・実行を止めますが、判定そのものは守りません。文字コードの厳密な復号、DTD の拒否、1 部品 32 MiB の上限で、届く面を狭くしています。
- VBA のソースは、xlide が上限なしに展開します。マクロのブック（`vba_project` の警告）は、メモリを多く使うことがあります。
- 細工したファイルで、許可しているツールを通して、xlide が多くの時間やメモリを使うことがまだありえます。例（測った値は[テストレポート](docs/work/20261124_workbook-intake/test-report.md#review-5)にあります）: 長い共有数式を読む、1 行に大量のセルがある、クエリが数千件ある、VBA の行の継続が多い。xlide は sandbox の外で動き、メモリの上限がありません。重くなったら、そのセッションの Claude Code を止めて閉じます。それでも xlide のプロセスが残っていれば、通常のターミナルで、残ったものだけを止めます（sandbox の中のコマンドからは見えません）。`pgrep -fl 'xlide-mcp.*--read-only'` でプロセスを一覧します（uvx と、それが起動する Python の両方が出ます）。ほかの Claude Code のセッション（IDE やデスクトップのアプリのものを含む）が動いていると、その xlide も出ます。どれが残ったものか分からなければ、ほかのセッションも閉じてから一覧し直し、出た PID を `kill` で止めます。Claude Code を閉じたときに xlide も終わるかは、確かめていません。最も重い形（計算、VBA の静的な解析、正規表現の検索）はフックが止めます。
- エージェントのチーム（実験的な機能、`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`）は切ってください。有効にすると、ブックを読むエージェントがほかの仲間に直接話しかけられることがあるため、この変数が空でない値（`0` を含む）を持つ間は、フックがすべての xlide の呼び出しを止めます（`agent_teams_enabled`）。この確かめは、フックのプロセスに渡る環境だけを見ます。起動の引数 `--agent-teams` でもエージェントのチームは有効になり、そのときフックは見分けられません。その代わりに、スキルは、Agent ツールに `name` か `team_name` の引数があると止まります。Claude Code は、エージェントのチームが有効な間だけ、これらの引数を足します（Claude Code 2.1.332 の本体を読んで確かめました）。`--agent-teams` を付けて Claude Code を起動しないでください。
- プラグインの MCP の定義（`mcp/xlide.json`）が固定するのは xlide-mcp と 4 つの依存だけです。ほかの依存は、uv が環境を作るときに解決します。後の起動で作り直すこともあるので、新しい版はどの起動でも入りえます（下の依存のセキュリティの修正を受け取るため）。
- 入力の確認は、AskUserQuestion の画面に人が答えることに頼ります。ほかのプラグインのフックや SDK のホストが答えを埋める環境では、人の確認なしに承認が記録されることがあります。
- PreToolUse のフックは並行して動き、ほかのプラグインや自分のフックは `updatedInput` で入力を書き換えられます。ガードが許可した後で書き換えられると、承認や検査を通らない入力で xlide が動くことがあります（受取用フォルダの外は xlide 自身が止めます）。入力を書き換えるフックを入れないでください。
- ツール名には `mcp__plugin_workbook-intake_xlide__` が付きます（例: `mcp__plugin_workbook-intake_xlide__xlide_doctor`）。サーバー名だけを書いた matcher（`mcp__xlide__.*`）には当たりません。
- プラグインのサブエージェントは自分の MCP サーバーを持てないので、xlide はメインの会話からも見えます。メインの会話からの呼び出しは、フックが止めます。
- フックの許可は、確認を省くだけです。settings の deny と ask の規則は残ります。
- ファイル名の見せかけ（似た文字、特殊な空白、結合文字）は、完全には防げません。その名前の実ファイルが受取用フォルダに要ります。
- `.xls` は扱えません。xlide が `.xlsb` のシートを読めるのは Windows だけです（macOS では、シートのツールが `.xlsb` を拒否します）。
- 承認の記録は、プラグインのデータの置き場所にあります。sandbox の中のコマンドがそこへ書ける環境では、承認を偽れます。
- プラグインのキャッシュが sandbox から書ける環境では、フックを書き換えられます。GitHub のアカウントが乗っ取られると、悪い更新を配られうるので、SHA で固定して自動更新を切っておくと、自分で確かめた版だけを使いやすくなりますが、防げるわけではありません。
- uv の取得元は、環境変数（`UV_DEFAULT_INDEX` など）で変えられます。
- xlide は `uvx` を PATH から探して起動します。PATH の先頭に、sandbox から書ける場所を置かないでください。
- xlide は、uv のキャッシュ（`~/.cache/uv`、または `UV_CACHE_DIR`）から、sandbox の外で動きます。sandbox のコマンドからそこへ書けないようにしてください。sandbox の書き込みの許可に入れず、`~` で起動するセッションでは[推奨の設定](#recommended-settings)の uv の項目を足します。そこで書き換えられたコードは、次に xlide が起動したときに、あなたの権限で動きます。`--python 3.15` で uv が選ぶ Python（`uv python find 3.15` で確かめられます）も同じで、キャッシュの外にあることがあります。uv が管理しない Python（mise などで入れたもの）と、`uvx` 自身の置き場所は、推奨の設定では守れません。
- macOS だけです。xlide の Windows 向けの live 系のツールは使いません。
- スキルは Read の deny を `workbook-intake-read-check.xlsx` という 1 つの名前で確かめるので、フォルダより狭い deny（例: `Read(~/workbook-intake/**/*.xlsx)`）は、正しい規則と見分けられません。規則は、[必須の設定](#required-settings)のとおりフォルダ全体に書いてください。
- 守りの対象外: このプラグインなしで xlide を使う人、Google Sheets のコネクタ。

<a name="troubleshooting"></a>

## トラブルシューティング

入力の確認のフックが返す文（`workbook-intake: consent=...`、`warnings_ack=...`）。記録できたときは `consent=recorded; check=<状態>; failures=...; warnings=...` か `warnings_ack=recorded` です。記録されなかったときの `reason=` は次のとおりです。

| 理由 | 意味 |
| --- | --- |
| `bad_input` | フックの入力かセッション ID を読めない |
| `question_mismatch` | 固定の質問と違う |
| `not_confirmed` | 答えが「確認した」「続ける」ではない |
| `path_not_absolute` | パスが絶対パスではない |
| `intake_dir_invalid` | 受取用フォルダが絶対パスでない、ない、ディレクトリでない、シンボリックリンク、`/` そのものか実体が `/`、またはパスに `:` を含む |
| `outside_intake` | ファイルが受取用フォルダの外にある |
| `not_regular_file` | 通常のファイルではない |
| `unsupported_extension` | 対象外の拡張子 |
| `file_too_large` | 100 MiB を超える |
| `path_not_canonical` | パスが実体のパスと違う、または前後に空白か制御文字がある |
| `file_changed` | 検査のあいだにファイルが変わった |
| `consent_store_unavailable` | 記録を書けない（プラグインのデータの置き場所がない、または記録を最後まで書けなかった） |
| `no_consent` | このファイルの中身に、入力の確認の記録がない |
| `internal_error` | フックの想定外のエラー |

xlide を守るフックの拒否（`workbook-intake: <理由>`。必要なら括弧の中に不合格か警告のコード）:

| 理由 | 意味 |
| --- | --- |
| `not_plugin_server` | このプラグインの xlide のツールではない（プロジェクトの xlide など）、または Claude Code がサーバーの由来を渡していない（古い版） |
| `tool_not_allowed` | 許可リスト（`hooks/allowed-tools.txt`）にないツール |
| `wrong_caller` | 呼び出し元が `workbook-intake:excel-analyst` ではない。スキルの最初の確かめでは、メインの会話からのこの拒否が 1 回返るのが正常 |
| `unexpected_path_argument` | `file_path` 以外にパスらしい引数がある |
| `calculation_not_allowed` | 計算を求める呼び出し（`calculate=true` など）。xlide の計算エンジンは上限なくメモリを使いうるため |
| `regex_not_allowed` | 正規表現の検索を求める呼び出し（`is_regex=true`）。xlide は渡された正規表現を時間の上限なしに当てるため |
| `query_too_long` | 256 文字を超える検索の文字列（`query`）。大文字小文字を区別しない検索の手間は、本文の長さと文字列の長さの掛け算で増えるため |
| `agent_teams_enabled` | エージェントのチームが有効（`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` が空でない値を持つ）。切ってから Claude Code を起動し直してください |
| `missing_file_path` | ツールに `file_path` が要る |
| `bad_input` | フックの入力を読めない |
| `outside_intake`・`path_not_absolute`・`intake_dir_invalid`・`not_regular_file`・`unsupported_extension`・`file_too_large` | 上の表と同じ |
| `path_not_canonical` | 上の表と同じ（そのようなパスは、フックと xlide とで別のファイルに解決されうるため） |
| `consent_store_unavailable`・`no_consent` | 上の表と同じ |
| `check_failed` | 検査が不合格（不合格のコードが続く） |
| `check_timeout` | 検査が 20 秒を超えた。XML が合計でおよそ 200 MB 以上のブック（大きなシートが多い 50 MB の `.xlsx` など）で起きやすい。検査は読むたびに行う |
| `sandbox_missing` | `sandbox-exec` がない |
| `check_error` | 検査の結果を使えない、または検査のあとにファイルが変わった |
| `warnings_not_acknowledged` | 警告があり、警告の確認が記録されていない |
| `python_missing` | Command Line Tools の `python3` が見つからない（xlide の呼び出しはすべて止まる） |
| `internal_error` | フックの想定外のエラー |

フックが拒否したら、スキルは止まって理由を伝えます。別の方法でファイルを読もうとはしません。

スキルが最初の確かめで止まり、`xlide_doctor` の結果が返ったか、許可の確認が出たときは、このセッションで xlide を守るフックが動いていないか、mod が、フックの拒否を上書きしたか、呼び出しに自分で答えています。設定の優先順位を当てた後の `disableAllHooks` が `true` のとき（どの設定ファイルでも設定できます）、または管理設定の `allowManagedHooksOnly` が有効なときに、フックは止まります（管理設定の `enabledPlugins` で強制したプラグインのフックなど、例外があります）。mod の件は、組み込みの guard が読み込まれない環境のほか、組織の mod や管理者の設定でも起きます（どちらも[制限](#limitations)を見てください）。フックが動き、ツールの呼び出しを承認する mod がなくなるまで、このプラグインを使わないでください。ほかの理由で拒否されたときは、上の表を見てください。スキルが Read の確かめで止まったときは、受取用フォルダへの `Read(...)` の deny がないか、フォルダに当たっていません。[必須の設定](#required-settings)のとおりに足してください（別のフォルダなら `Read(//abs/path/**)` の形）。ツールの呼び出しを承認する mod があるときも、ここで止まることがあります（[制限](#limitations)）。その Read の許可の確認が出たときは、許可しないでください。Read をセッション全体で止めている（例: `--disallowedTools Read`）ときも、Read の確かめは deny の拒否を返さないので、スキルは止まります。Read を止めずに、[必須の設定](#required-settings)の deny を足して起動してください。スキルが最初の確かめで、Agent ツールに `name` か `team_name` の引数があるために止まったときは、エージェントのチームが有効です。`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` を外すか空にし、`--agent-teams` を付けずに、Claude Code を起動し直してください。スキルは、Agent ツールの定義が見えないときも止まります。そのセッションでは、どのみちサブエージェントを起動できません。

インストールの最後の確かめで、`/sandbox` の Overrides のタブの今の値が "Strict sandbox mode" でないときは、`allowUnsandboxedCommands: false` が読み込まれていないか、より優先される設定（managed settings や `--settings` など）が `true` にしています。選べない表示で、"Current setting" が "Allow unsandboxed fallback" なら、上位の設定が決めています。どちらでも、スキルの確かめは通ることがあります。直せないときは、このプラグインを使わないでください。`/sandbox` は対話のセッションでしか開けないので、`-p` や Agent SDK で使うときも、同じ settings で起動した対話のセッションで確かめます。

`doctor.sh` の項目: `macos`（macOS ではない）、`uvx`（uv が PATH にない）、`python3`（Command Line Tools がない、またはその python が root の持ち物でない）、`sandbox_exec`（`/usr/bin/sandbox-exec` がない）、`intake_dir_valid`（受取用フォルダの指定を、フックが使えない: 絶対パスでない、`/` そのもの、`:` を含む、symlink、ディレクトリでない、実体が `/`。`~user` の形は使えない）、`bash_sandboxed`（Bash が sandbox の中で動いていない。sandbox が無効、または必須の設定がない。`sandbox-exec` が、確かめている文と違う文で失敗したときも出る。その文は macOS 26.7.1 で確かめた）、`intake_dir_protected`（sandbox の中の Bash による受取用フォルダの一覧が、`Operation not permitted` で拒否されなかった。必須の設定がない、sandbox が無効、フォルダがない）。`bash_sandboxed` は、何かの Seatbelt の sandbox の中なら `ok` になり、Claude Code の sandbox とほかのものを見分けません。sandbox が効いていて、受取用フォルダの `denyRead` がなく、macOS のプライバシーの保護（書類のフォルダなど）が一覧を止めているときも、`intake_dir_protected` は `ok` になる見込みです（sandbox の外では、保護が同じ文で一覧を止めることを確かめました。sandbox の中では確かめていません）。そのあいだは、同じターミナルのアプリから動かした Command Line Tools の `python3`（フックが使うもの）も、フォルダのファイルを開けませんでした（2026-11-30、macOS 26.7.1。書類のフォルダの許可を求める画面で許可しなかったとき）。そのため、ブックは解析できない見込みです。ただし、その画面で許可すると、そのセッションの残りのあいだ、sandbox の中の Bash もフォルダを読める見込みです（確かめていません）。受取用フォルダをそのような保護される場所に置くときは、[必須の設定](#required-settings)の `denyRead` がそのフォルダに当たっていることを、settings で確かめてください。確かめるまで、その画面は許可しないでください。

xlide のツールが見えないときは、次の順に見ます。

1. `/mcp` で、`plugin:workbook-intake:xlide` の状態を見ます。つながる途中なら、つながってからスキルを始め直します（MCP のサーバーは既定で裏でつながり、つながったものからツールが使えるようになります。初回は、uvx が Python とパッケージを取得するので時間がかかります）。つながらなかったときの原因には、uv がない、初回の取得に失敗した、初回の取得が起動の待ち時間（`MCP_TIMEOUT`。既定は 30 秒）を超えた、などがあります。待ち時間を超えたときは、`MCP_TIMEOUT` を延ばして起動し直します（[env-vars](https://code.claude.com/docs/en/env-vars.md)）。無効になっていれば（`/mcp` で切った、`disabledMcpServers`）、`/mcp` で有効にし直します（[mcp](https://code.claude.com/docs/en/mcp.md)）。
2. `/plugin` の Errors のタブで、プラグインの読み込みのエラーを見ます。
3. 起動のしかたを見ます。`--safe-mode` では、プラグインも MCP のサーバーも読み込まれません。`--strict-mcp-config` ではプラグインのサーバーが外れ、`--disallowedTools` に `mcp__*` などを渡すと MCP のツールが外れます（[cli-reference](https://code.claude.com/docs/en/cli-reference.md)）。settings の `permissions.deny` に、MCP のツールやこのサーバーを名前だけで挙げた規則があるときも、同じように外れる見込みです（確かめていません）。
4. 管理設定を見ます。`managed-mcp.json` があると、プラグインの MCP のサーバーは使えません。managed settings の `deniedMcpServers` に当たるサーバーと、`allowedMcpServers` があるときにそこに入っていないサーバーは、`/mcp` から消えます（[managed-mcp](https://code.claude.com/docs/en/managed-mcp.md)）。
5. `/mcp` に、プラグインのもの（`plugin:workbook-intake:xlide`）がなく、名前によらず、xlide-mcp を同じ `uvx` のコマンドで動かすサーバーがあるなら、[プロジェクトの xlide](#project-xlide)を見てください。サーバーを選ぶと出る `Command` の行に `uvx` と `xlide-mcp` があるものが、候補です。`/mcp` で切ったサーバー（`◯`）も候補に入ります。候補の定義（`Config location` の行のファイル）の `command` と `args` を、プラグインの [`mcp/xlide.json`](mcp/xlide.json) と、版の指定まで比べてください。比べるのは、両方の `${...}` を、そのセッションの環境変数の値に置き換えた後の値です。プラグインの `--root` は、`WORKBOOK_INTAKE_DIR` がなければ `~/workbook-intake` になります（`/mcp` の表示では、この既定の値が省かれます）。Claude Code は、置き換えた後の値で比べる見込みです（確かめていません）。違うときは、重複ではない見込みなので、消さずに、ほかの手順を見てください。

スキルは AskUserQuestion で入力の確認を求めるので、AskUserQuestion が使えないセッション（`permissions.denyInsteadOfPrompting` が `true`、`--disallowedTools` で外した、など）では進められません。`--tools` は組み込みのツールを絞るので、そこに挙げなければ AskUserQuestion も外れる見込みです（確かめていません）。

<a name="maintenance"></a>

## メンテナンス

作者は、プライベートの時間が許す範囲で保守します。定期的な更新も、Issue や PR への返事も、約束はしません。

- 版を固定しています（xlide-mcp 1.2.4 と依存 4 つ）。それらにセキュリティの修正が出ても、作者が固定を上げるまでは入りません。ほかの依存は固定していません。uv が環境を作るとき（後の起動で作り直すこともあります）に解決するので、それらの修正（とほかの新しい版）は、固定を上げなくても入ります。
- マーケットプレイスをコミットの SHA で固定し、自動更新を切っておいてください。SHA を動かす前に、差分を読んでください。動かし方は[固定を新しいコミットに動かす](#pin-update)にあります。
- 急ぐときは、リポジトリを fork して、自分で固定を上げてください（MIT）。
- 作者の手順は [docs/runbooks/maintenance.md](docs/runbooks/maintenance.md) にあります（日本語）。

<a name="license"></a>

## ライセンス

MIT ライセンスです。[LICENSE](LICENSE) ファイルを見てください。

[xlide-mcp](https://github.com/WilliamSmithEdward/xlide_mcp) の作者と、その土台のライブラリの作者に感謝します。どれも MIT です。このリポジトリには含まれず、サーバーの起動時に `uvx` が PyPI から取得します。
