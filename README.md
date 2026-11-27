# atcoder-env

macOS の `atcoder-cli-nodejs` 設定ディレクトリで使っている、Pythonテンプレートとコンテスト取得・テスト用スクリプトです。

## ファイル

| ファイル | 役割 |
|---|---|
| `python/main.py` | `acc` が問題作成時にコピーする現在のテンプレート |
| `python/main_bare.py` | `new.sh` が使うテンプレート。現在の `main.py` とは内容が異なる |
| `python/template_full.py` | 関数・アルゴリズム・ライブラリをまとめた参照用テンプレート。元のファイル名は `main copy.py` |
| `python/template.json` | `acc` のテンプレート設定。提出対象は `main.py` |
| `python/contest.sh` | コンテストを取得し、問題ごとのフォルダとサンプルを用意する |
| `python/abc.sh` | ABC番号を受け取り `contest.sh` を呼び出す |
| `python/t.sh` | 問題のサンプルテストを実行し、結果を記録する |
| `python/addtest.sh` | サンプル入力・出力ファイルを追加する |
| `python/new.sh` | ローカルの問題フォルダを作る |
| `python/mkbare.py` | `main.py` からコメント・docstringを除いた `main_bare.py` を生成する |
| `python/.tools/oj` | `online-judge-tools` の更新確認を無効にして実行するラッパー |
| `python/.coach-tools/record_test.py` | テスト時のコード・サンプル・出力・終了コードを `.coach-logs/` に記録する |

`template_full.py` は標準入力の読み取りを含むため、`import` して使うライブラリではありません。必要な関数を参照・コピーするためのテンプレートです。

## 実行環境

- コンテスト取得とテスト補助スクリプトは macOS / zsh を前提にしています。`contest.sh` は macOS の `sed -i ''` を使います。
- テンプレート内の実行コマンドは `$HOME/Library/Preferences/atcoder-cli-nodejs/python/` を参照します。別のclone先から使う場合は、この配置への反映またはパスの調整が必要です。
- `acc`、`oj`、Python環境、ログイン状態は既存環境のものを使います。このリポジトリには同梱しません。
- `.tools/oj` の実行環境は `/usr/bin/python3` です。このPythonから `onlinejudge_command` を読み込める必要があります。
- `t.sh` は `python/.venv/bin/python` を優先し、なければ `/usr/bin/python3` を使います。
- 解答用Pythonには、使用するテンプレートに応じて `networkx`、`sortedcontainers`、`ac-library-python` が必要です。参照用テンプレート内の `uv run` コマンドは NetworkX 3.5 を指定しています。

既存の atcoder-cli 設定ディレクトリへ配置した場合、次の設定を使います。

```sh
acc config default-template python
acc config default-task-choice all
acc config default-test-dirname-format tests
acc config oj-path "$HOME/Library/Preferences/atcoder-cli-nodejs/python/.tools/oj"
```

個人の `config.json` とログイン情報の `session.json` は含めていません。認証は利用する環境で行ってください。

## 使い方

次のコマンドは、配置先の `python/` 内で実行します。

```sh
zsh contest.sh abc463
zsh contest.sh arc 180
zsh abc.sh 463
zsh t.sh abc463 a
zsh addtest.sh abc463/a 2
bash new.sh practice/a
```

`contest.sh` は既存コンテストの不足問題・サンプルも取得します。IDの解釈だけを確認する場合は、通信を行わない `DRYRUN` を使えます。

```sh
DRYRUN=1 zsh contest.sh arc 5 awc 144
# arc005
# awc0144
```

## 移行時点の状態

この構成では、元ディレクトリのコードを維持し、`main copy.py` の名前を `template_full.py` に変更しています。

- `main.py` と `main_bare.py` は同期していません。`mkbare.py` を実行すると `main_bare.py` が現在の `main.py` から上書き生成されます。
- `new.sh` は既存の空でない `main.py` をスキップします。空の `main.py` がある場合は、そのファイルとサンプルファイルを作り直します。
- 解答、C++ライブラリ、仮想環境、ログ、IDE設定、バックアップは移行対象外です。
- AtCoderへのログイン・取得・提出を含む実通信は、この移行の検証では行っていません。
