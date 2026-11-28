#!/bin/zsh
# テストサンプル(.in/.out)を1コマンドで追加する。既存の最大番号の続きで採番（上書きしない）。
#
# usage:
#   zsh addtest.sh                  今いるフォルダの tests/ に 1組 追加  ← 問題フォルダで作業中はこれ
#   zsh addtest.sh 3                今いるフォルダの tests/ に 3組 追加
#   zsh addtest.sh ty90/048         そのフォルダに 1組 追加
#   zsh addtest.sh ty90/048 3       そのフォルダに 3組 追加
#   zsh addtest.sh "__DIR__"        __DIR__ 未置換でも「今いるフォルダ」として扱う（コピペ救済）
#   （相対パスは「今いるフォルダ基準」→ 無ければ python/ 基準。絶対パスもOK）
#
# 中身は空。作った .in / .out にサンプルを貼って oj t で使う。
set -eu
script_dir="${0:A:h}"
orig_pwd="$PWD"

# ---- 引数の解釈 ----
# 数字だけの引数は「同名フォルダが実在すればフォルダ」「無ければ個数」
name=""
count=1
if (( $# >= 2 )); then
    name="$1"; count="$2"
elif (( $# == 1 )); then
    if [[ "$1" == <-> ]] && [[ ! -d "$orig_pwd/$1" && ! -d "$script_dir/$1" && ! -d "$1" ]]; then
        count="$1"
    else
        name="$1"
    fi
fi
# マスター python/main.py（__DIR__ 未置換）からのコピペ救済 → 今いるフォルダを対象に
if [[ "$name" == *__DIR__* ]]; then
    name=""
fi

# ---- 対象フォルダの決定 ----
if [[ -z "$name" ]]; then
    dir="$orig_pwd"                    # 今いるフォルダ
elif [[ "$name" == /* ]]; then
    dir="$name"                        # 絶対パス
elif [[ -d "$orig_pwd/$name" ]]; then
    dir="$orig_pwd/$name"              # cwd 基準（優先）
elif [[ -d "$script_dir/$name" ]]; then
    dir="$script_dir/$name"            # python/ 基準
else
    dir="$orig_pwd/$name"              # 新規なら cwd 基準で作る
fi
dir="${dir:A}"

# 事故防止: フォルダ未指定（今いるフォルダ扱い）なのに、その実体が一時領域を指している場合は止める。
# シェルが「移動/削除されたフォルダ」に張り付いていると、プロンプトの表示と実体がズレる
# （zsh script.sh は別プロセスなので cwd をカーネルから取得する＝古い実体を見る）。
if [[ -z "$name" && ( "$dir" == /private/tmp/* || "$dir" == /tmp/* || "$dir" == /var/folders/* ) ]]; then
    echo "error: 今いるフォルダの実体が一時領域を指してる:" >&2
    echo "    $dir" >&2
    echo "  シェルが移動済みフォルダに張り付いてる可能性。cd し直してからもう一度:" >&2
    echo "    cd \"\$PWD\"   # or  cd ${script_dir}/ty90/048  のように入り直す" >&2
    echo "  一時領域が本当に対象なら、フォルダを明示して: zsh ${0:A} \"$dir\"" >&2
    exit 1
fi

tests="$dir/tests"

# tests/ も main.py も無い所は「フォルダ違い」の可能性が高いので止める
if [[ ! -d "$tests" && ! -e "$dir/main.py" ]]; then
    echo "error: $dir は問題フォルダじゃないみたい（tests/ も main.py も無い）" >&2
    echo "  問題フォルダに cd して引数なしで実行するか、フォルダを指定して:" >&2
    echo "    zsh ${0:A} ty90/048" >&2
    exit 1
fi
mkdir -p "$tests"

# ---- 既存 sample-<数字>.in の最大番号（無ければ 0）----
max=0
for f in "$tests"/sample-*.in(N); do   # (N) = nullglob
    n="${${f:t:r}#sample-}"
    if [[ "$n" == <-> ]] && (( n > max )); then
        max=$n
    fi
done

for i in $(seq 1 "$count"); do
    num=$((max + i))
    : > "$tests/sample-$num.in"
    : > "$tests/sample-$num.out"
    echo "created: ${tests}/sample-${num}.{in,out}"
done
