# atcoder-env

macOS・Linux・WindowsのWSLで使う、AtCoder用Pythonテンプレートと問題取得・テスト用スクリプトです。WindowsではWSL内で以下の手順を実行してください。

## 1. 前提ツール

Git、Python 3.11以上、Node.jsとnpm、Bash、zshを用意します。macOSではzshとBashは標準搭載です。PythonとNode.jsは各公式配布などで導入してください。

Ubuntu・UbuntuのWSLでは、Git・Python・シェルを次のように導入できます。ディストリビューション付属のPythonが3.11未満の場合は、先に3.11以上を別途導入してください。Node.jsはnpmを含む環境を用意します。CIではNode.js 24を使用します。

```sh
sudo apt-get update
sudo apt-get install -y git python3 python3-venv bash zsh
python3 --version
node --version
npm --version
```

`acc`（atcoder-cli）はコンテスト・問題フォルダの作成や提出を担当し、`oj`（online-judge-tools）はサンプル取得・テストを担当します。

## 2. CLIとPython依存を導入する

```sh
npm install -g atcoder-cli
git clone https://github.com/ToRaAaAaAaaaaaa/atcoder-env.git
cd atcoder-env
python3 -m venv python/.tools/venv
python/.tools/venv/bin/python -m pip install -r python/requirements.txt
```

`requirements.txt`には、`setuptools`、`online-judge-tools`、`networkx==3.5`、`sortedcontainers`、GitHubから導入する`ac-library-python`を記載しています。Gitとインターネット接続が必要です。システムPythonへのpipインストールは不要です。

`t.sh`と`python/.tools/oj`は、`python/.tools/venv/bin/python`、既存の`python/.venv/bin/python`、PATH上の`python3`の順で実行環境を選びます。上記手順では専用の`.tools/venv`を使用します。仮想環境はGit管理しません。

## 3. テンプレートを登録する

cloneしたリポジトリの直下で、Bashまたはzshから実行します。

```sh
template_dir="$(pwd -P)/python"
config_dir="$(acc config-dir)"
mkdir -p "$config_dir"
if [ "$template_dir" = "$config_dir/python" ]; then
    echo "設定ディレクトリに配置済みです"
elif [ -L "$config_dir/python" ] && [ "$(cd "$config_dir/python" 2>/dev/null && pwd -P)" = "$template_dir" ]; then
    echo "登録済みです"
elif [ -e "$config_dir/python" ] || [ -L "$config_dir/python" ]; then
    echo "既存の $config_dir/python を確認してください。登録は変更していません。" >&2
else
    ln -s "$template_dir" "$config_dir/python"
fi
```

既存の`python`ディレクトリや別のシンボリックリンクがある場合は、その環境を使うか、自分で退避してから登録してください。リンク切れも自動上書きしません。登録が完了してから次を実行します。

```sh
acc config default-template python
acc config default-task-choice all
acc config default-test-dirname-format tests
acc config oj-path oj
export PATH="$(acc config-dir)/python/.tools:$PATH"
acc check-oj
```

**新しい端末を開くたびに、上記の`export PATH=...`を実行してください。** この手順はシェル設定ファイルを書き換えません。`acc`のoj確認はパスを引用せず実行するため、`oj-path`には空白を含む絶対パスを設定せず、`oj`というコマンド名を設定します。

ログインは利用者が必要に応じて行います。認証情報はリポジトリに含めていません。

```sh
acc login
oj login https://atcoder.jp/
```

## 4. 問題を取得・テストする

コンテスト取得などは、登録した`python/`内で実行します。

```sh
cd "$(acc config-dir)/python"
zsh contest.sh abc463
zsh contest.sh arc 180
zsh abc.sh 463
zsh t.sh abc463 a
zsh addtest.sh abc463/a 2
bash new.sh practice/a
```

`contest.sh`は既存コンテストの不足問題・サンプルも取得します。コンテストIDの解釈だけなら通信は不要です。

```sh
DRYRUN=1 zsh contest.sh arc 5 awc 144
# arc005
# awc0144
```

各テンプレート内の次のコマンドは、対象の問題フォルダをカレントディレクトリにして実行します。`acc config-dir`から登録先を解決するので、clone先に空白があっても利用できます。
`t.sh`は`python/`直下から引数なしで実行して、問題を一覧から選ぶこともできます。

```sh
zsh "$(acc config-dir)/python/t.sh"
zsh "$(acc config-dir)/python/addtest.sh" "$PWD"
```

`new.sh`は`main_bare.py`をコピーし、なければ`main.py`を使います。空でない既存の`main.py`はスキップします。空の`main.py`がある場合は、そのファイルと`sample-1.in`・`sample-1.out`を作り直します。新しいサンプルファイルに入力・期待出力を貼ってください。任意URLから取得する場合は`oj d <問題URL> -d <問題フォルダ>/tests/`も使えます。

補助コマンドは`acc`が使える環境を前提にしています。既存の`addtest.sh`には、パス内の文字列`__DIR__`を未置換のプレースホルダーと解釈する制限があるため、この文字列を含むディレクトリ名は避けてください。

## テンプレートと補助ファイル

| ファイル | 役割 |
|---|---|
| `python/main.py` | `acc`が新しい問題へコピーする現在のテンプレート |
| `python/main_bare.py` | `new.sh`用。現在の`main.py`とは内容が異なる |
| `python/template_full.py` | 関数・アルゴリズムを参照・コピーするための詳しいテンプレート。元の名前は`main copy.py` |
| `python/template.json` | `acc`の設定。提出対象は`main.py` |
| `python/contest.sh` / `abc.sh` | コンテスト取得とABC用の短縮呼び出し |
| `python/t.sh` | サンプルテストを実行する |
| `python/addtest.sh` / `new.sh` | サンプル追加とローカル問題作成 |
| `python/mkbare.py` | `main.py`からコメント・関数等のdocstringを除去して`main_bare.py`を上書き生成 |
| `python/.tools/oj` | ojの更新確認を無効にするラッパー |
| `python/.coach-tools/record_test.py` | テスト時のコード・サンプル・出力・終了コードを`.coach-logs/`に記録 |

`template_full.py`は標準入力を読み取るため、importするライブラリではありません。`mkbare.py`は利用者が明示的に実行した場合だけ`main_bare.py`を上書きします。このセットアップで既存の解答を生成し直す処理は行いません。

テンプレートの出典URLコメントを保持しています。リポジトリを非公開に変更したり、非公開リポジトリへforkしたりした場合、第三者が出典URLを参照するにはアクセス権または公開された参照先が必要です。

## 検証

```sh
python/.tools/venv/bin/python python/test_environment.py
python/.tools/venv/bin/python python/test_environment.py --integration
```

通常のテストはCLIをstubに置き換えます。`--integration`は実際の依存モジュール、ojによるAC・WA、分離したHOMEと設定ディレクトリでのacc登録・oj確認を必須として実行します。どちらもAtCoderには接続しません。CIはLinuxとmacOS、Python 3.11と3.14で実行します。WSL実機やAtCoderログイン・取得・提出を含む通信は、このテストでは検証しません。

公式情報: [atcoder-cli](https://github.com/Tatamo/atcoder-cli)、[online-judge-tools](https://github.com/online-judge-tools/oj)。
