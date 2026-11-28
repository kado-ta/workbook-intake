---
status: in-progress
created: 2026-11-28
---

# 試験記録

<a name="related"></a>

## 関連

- 計画: [plan.md](plan.md)（レビューで変えたことは[その節](plan.md#review-changes)）
- 調査: [research-path-escape.md](research-path-escape.md)、[research-plugin-update.md](research-plugin-update.md)

<a name="checks"></a>

## 手元の検査

2026-11-28、ブランチ `docs/dotfiles-161-followup`、Claude の sandbox の中で実行した。

| コマンド | 結果 |
| --- | --- |
| `python3 -B -m unittest discover -s tests -t .` | 各コミットの後に OK（最後は `9867eac` で、`sandbox-exec` を使う 24 件はスキップ） |
| 変えた文書のリンクとアンカーの検査（文書内と文書間の参照先・アンカーの一意） | 問題 0 件 |
| `tests/test_repository.py` の、ホームのパスを含まないことの検査 | OK（パスの試験のフォルダ名を `top` にしてから） |

`sandbox-exec` を使うテストは、sandbox の中では入れ子で動かないのでスキップされる。macOS の CI のジョブで動く。

<a name="review-1"></a>

## `/review` の 1 回目

専門レビュー（Testing・Maintainability・Security・Performance・Simplification）、Red Team、敵対的レビュー（Claude）を出した。Codex の外部のパスは、作者の規則（Codex は人が通常のターミナルで動かす）により、`/review` の中では動かしていない。QA の確かめ（全体のテスト、リンクの検査）は通った。

| 指摘 | 出どころ | 採否 | 対応 |
| --- | --- | --- | --- |
| インストールの最後の確かめ（`ls` が `Operation not permitted`）が誤り。`Read(...)` の deny があると直接の `ls` は権限の判定で先に拒否され、`denyRead` だけでも同じ文言になる | Security・Red Team・敵対的 | 採用（人の判断 D1） | スキル自身の最初の確かめに替えた（`d54ce88`） |
| 外す手順で、フックとプロジェクトの xlide の無効化を外してからフォルダを空にしている | Security・敵対的 | 採用（D2） | 空にすることを最初にした（`c64ae84`） |
| 1 つのプロジェクトで使うとき、拒否がそのプロジェクトにしか効かない（この PR より前から） | core・Red Team・敵対的 | 採用（D3） | ユーザー設定を勧める形にした（`4ee58d6`）。2 回目で説明を直した |
| 推奨の設定の例が必須のキーを含まず、貼ると必須の設定を上書きしうる | Red Team・敵対的 | 採用（D4） | 完成形にし、テストを足した（`6b531dd`） |
| 固定を動かす手順に、失敗したときの戻し方などがない | Red Team・敵対的 | 採用（D5） | 手順を足した（`15c8d68`） |
| ファイル 1 つを外へ移す経路を試していない | Red Team・敵対的 | 採用（D6） | 2 回目の試験で、拒否されることを確かめた（`faf0f16`、`be041d8`） |
| 英語版 README のアンカーと文書間のリンクのテストがない | Testing | 採用（D7） | テストを足した（`a1a81d0`） |
| `.claude/settings.json` が実際のセッションで効くことを確かめていない | Red Team・敵対的 | 採用（D8） | PR の後に、起動し直して確かめる（未完了） |
| 「どのツールにも書き換えさせない」の言い過ぎ、uv の環境変数、試したのが local スコープだけ、フォルダを移るときの書き方、runbook の表の限定、`env` の行の確かめ方、Plan のロールバックの説明 | core・各専門・Red Team・敵対的 | 採用（自動で直した） | `82176be` |
| ほかの MCP サーバーがファイルを読める、キャッシュの版を共有する | Security・Red Team | 付録（確信度 4 以下） | 2 回目で、ほかの MCP サーバーの件は制限に書いた |

<a name="review-2"></a>

## `/review` の 2 回目

1 回目と同じ構成で出した。QA の確かめ（全体のテスト、リンクの検査、スキルの確かめの順序）は通った。

| 指摘 | 出どころ | 採否 | 対応 |
| --- | --- | --- | --- |
| 「ユーザー設定に置けば、ほかのプロジェクトから読めず、ほかの作業も妨げない」は言い過ぎ。ユーザー設定の `sandbox.enabled: true` はすべてのプロジェクトの Bash に効き、プロジェクトの settings は sandbox を切れる（公式ドキュメントで確かめた） | Security・敵対的 | 採用（D9） | 影響を書き、`Read(...)` の deny だけをユーザー設定に置く分け方を示した（`9867eac`）。上書きは制限に書いた（`8c77f33`） |
| スキルの Step 0 の順序と、完成形の例をテストで守る | Testing | 採用（D10） | テストを足した（`d8791ef`） |
| 外す手順が、複数の場所に入れた場合を考えていない | Maintainability・Security・敵対的 | 採用（自動で直した） | `8c77f33` |
| インストールの確かめを新しいセッションで行い、3 つの結果を目で見る。sandbox の外で動かす許可を出さない。壊れた settings のまま続けない | Security・敵対的 | 採用（自動で直した） | `8c77f33` |
| Release の本文は書き換えられるので、SHA をタグから引く | Security・敵対的 | 採用（自動で直した） | `git ls-remote ... 'refs/tags/v<版>^{}'` で引けることを確かめてから書いた（`8c77f33`） |
| 固定を動かす手順の、user スコープの場合と行き止まり、セッションを閉じてから変えること | Red Team・敵対的 | 採用（自動で直した） | `8c77f33` |
| `sandbox.excludedCommands` に入れたコマンドは sandbox の外で動く | Red Team | 採用（自動で直した） | 制限に書いた（`8c77f33`） |
| パスの試験は `--settings`（admin-required）の条件で、出力はモデルが書き写したもの | Red Team・敵対的 | 採用（自動で直した） | runbook と調査の記録に書いた（`8c77f33`） |
| 英語版の言い切り、Plan の古い本文 | Maintainability・敵対的 | 採用 | `9867eac`、`8c77f33` |
| runbook の 95 行目の `--jq .object.sha` はタグのオブジェクトの SHA を返す | 敵対的 | 不採用 | 比べる相手の `git rev-parse v<版>` も、注釈付きタグではタグのオブジェクトの SHA を返す。同じものどうしを比べているので誤りではない |
| 記録の SHA は合っていても、キャッシュの中身が違う場合がありうる | Red Team | 付録（確信度 4） | 手順 1 で版を上げたリリースのタグを選ぶので、起きにくい |

gstack の規則では、直しを入れた回の後は、直しのない回が出るまで重ねる（ここまでの 2 回はどちらも直しを入れたので、収束していない）。作者の規則（レビューは指摘への対応が決まったら終える）に従って、3 回目は回さず、次の Codex のレビューを別のモデルによる確かめとする。

<a name="codex"></a>

## Codex のレビュー

未記入。
