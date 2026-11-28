#!/bin/zsh
# 問題をテストする（ABC/ARC/AGC/AHC/ADT どれでも）。
#
# usage:
#   zsh t.sh                       python/ 直下で問題を選択、問題フォルダで直接実行
#   zsh t.sh 455 d                 abc455/d （数字だけなら ABC・3桁ゼロ埋め）
#   zsh t.sh arc180 a              ARC180 の a
#   zsh t.sh arc 180 a             シリーズ+番号+問題
#   zsh t.sh adt_all_20250312_1 c  ADT
#   zsh t.sh ty90/048              フォルダを直接指定（python/ 基準 or 絶対パス）
set -eu
BASE="${0:A:h}"

resolve_id() {   # コンテストIDの正規化は contest.sh に委譲（DRYRUN=1 で解決結果だけ返る）
    if [[ "$1" == <-> ]]; then printf 'abc%03d' "$1"; else DRYRUN=1 zsh "$BASE/contest.sh" "$@"; fi
}

case $# in
    0) DIR="$PWD" ;;
    1) if [[ -d "$BASE/$1" ]]; then DIR="$BASE/$1"; elif [[ -d "$1" ]]; then DIR="$1"
       else echo "not found: $1" >&2; exit 1; fi ;;
    2) DIR="$BASE/$(resolve_id "$1")/$2" ;;
    3) DIR="$BASE/$(resolve_id "$1" "$2")/$3" ;;
    *) sed -n '2,12p' "${0:A}" >&2; exit 1 ;;
esac
DIR="${DIR:A}"

if (( $# == 0 )) && [[ "$DIR" == "$BASE" ]]; then
    if [[ ! -t 0 ]]; then
        print -ru2 -- '問題を一覧から選ぶには、端末から実行してください。'
        exit 1
    fi

    problems=()
    for main_file in "$BASE"/**/main.py(N); do
        problem="${main_file:h}"
        if [[ "$problem" != "$BASE" && -f "$main_file" && -d "$problem/tests" ]]; then
            problems+=("${problem#"$BASE"/}")
        fi
    done
    if (( ${#problems} == 0 )); then
        print -ru2 -- 'テストできる問題フォルダがありません。問題とサンプルを取得してください。'
        exit 1
    fi

    PS3='問題の番号を入力してください（q で終了）> '
    select problem in "${problems[@]}"; do
        if [[ "$REPLY" == q ]]; then
            exit 0
        fi
        if [[ -n "$problem" ]]; then
            DIR="$BASE/$problem"
            break
        fi
        print -ru2 -- '一覧の番号を入力してください。'
    done
    [[ "$DIR" != "$BASE" ]] || exit 1
fi

error=""
if [[ ! -f "$DIR/main.py" ]]; then
    error="not found: $DIR/main.py"
elif [[ ! -d "$DIR/tests" ]]; then
    error="not found: $DIR/tests/ （サンプル未取得？）"
fi
if [[ -n "$error" ]]; then
    print -ru2 -- "$error"
    if (( $# == 0 )); then
        print -ru2 -- '引数なしで実行するには、対象の問題フォルダへ移動してください。'
    fi
    exit 1
fi

RUN_PYTHON="$BASE/.tools/venv/bin/python"
[[ -x "$RUN_PYTHON" ]] || RUN_PYTHON="$BASE/.venv/bin/python"
[[ -x "$RUN_PYTHON" ]] || RUN_PYTHON="$(command -v python3)"
cd "$DIR"
"$RUN_PYTHON" "$BASE/.coach-tools/record_test.py" "$BASE/.tools/oj" t -c "${(q)RUN_PYTHON} main.py" -d ./tests/
