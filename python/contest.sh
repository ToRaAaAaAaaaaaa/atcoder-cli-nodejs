#!/bin/zsh
# AtCoder のコンテストを acc で取得して python/ 直下に展開する（ABC/ARC/AGC/AHC/ADT なんでも）。
#
# usage:
#   zsh contest.sh abc463                  ABC463
#   zsh contest.sh arc 180                 ARC180（シリーズ+番号でもOK。3桁に自動ゼロ埋め: arc 5 -> arc005）
#   zsh contest.sh agc070 ahc050           複数まとめて
#   zsh contest.sh awc 144                 AWC（AtCoder Weekday Contest。awcだけ4桁: awc0144）
#   zsh contest.sh adt_all_20250312_1      ADT（日付形式IDをそのまま）
#   zsh contest.sh https://atcoder.jp/contests/adt_all_20250312_1   URLを貼ってもOK
#
# 取得後、各 main.py の __DIR__ をその問題フォルダの絶対パスに置換する（ヘッダのコマンドがコピペで動く）。
# DRYRUN=1 を付けると、解決したコンテストIDを表示するだけで取得しない。
set -eu
export PATH="${0:A:h}/.tools:$PATH"
cd "${0:A:h}"                      # python/ 直下に作る

usage() { sed -n '2,12p' "${0:A}" >&2; exit 1; }
(( $# >= 1 )) || usage

# --- 引数をコンテストIDの並びに正規化 ---
# シリーズごとの桁数: awc だけ4桁 (awc0144)、他は3桁 (abc463 / arc180)
pad_id() { if [[ "$1" == awc ]]; then printf 'awc%04d' "$2"; else printf '%s%03d' "$1" "$2"; fi }
ids=()
i=1
argv_all=("$@")
while (( i <= $# )); do
    a="${argv_all[$i]}"
    # URL → ID（.../contests/<id>/... の <id> を取り出す）
    if [[ "$a" == *"/contests/"* ]]; then
        a="${a##*/contests/}"; a="${a%%/*}"; a="${a%%\?*}"; a="${a%%#*}"
    fi
    a="${a:l}"                                     # 小文字化
    # 「シリーズ 番号」の2語形式（例: arc 180）
    if [[ "$a" == (abc|arc|agc|ahc|awc) ]] && (( i < $# )) && [[ "${argv_all[$((i+1))]}" == <-> ]]; then
        ids+=("$(pad_id "$a" "${argv_all[$((i+1))]}")")
        i=$((i + 2)); continue
    fi
    # 「シリーズ+番号」1語形式（例: arc180 / arc5 → arc005）
    if [[ "$a" == (abc|arc|agc|ahc|awc)<-> ]]; then
        series="${a[1,3]}"; num="${a[4,-1]}"
        ids+=("$(pad_id "$series" "$num")")
        i=$((i + 1)); continue
    fi
    ids+=("$a")                                    # adt_... などはそのまま
    i=$((i + 1))
done

for id in "${ids[@]}"; do
    if [[ -n "${DRYRUN:-}" ]]; then
        echo "$id"
        continue
    fi
    if [[ -d "$id" ]]; then
        echo "exists: ${PWD}/$id（不足している問題を取得）"
        (cd "$id" && acc add --choice all) || exit 1
    else
    echo "=== acc new $id ==="
    acc new "$id" || exit 1
    fi
    #          # acc は取得失敗でも exit 0 を返すことがある
    if [[ ! -d "$id" ]]; then
        echo "failed: $id （IDが違う / 未公開 / ログイン切れ かも）" >&2
        continue
    fi
    # 中断してサンプルだけ欠けた問題も復旧する。
    for task_dir in "$id"/*(/); do
        if [[ -f "$task_dir/main.py" && ! -f "$task_dir/tests/sample-1.in" ]]; then
            task_label="${task_dir:t}"
            [[ "$task_label" == ex ]] && task_label=h
            "$PWD/.tools/oj" d "https://atcoder.jp/contests/$id/tasks/${id}_${task_label}" -d "$task_dir/tests" || exit 1
        fi
    done
    # __DIR__ を実パスへ置換
    for f in "$id"/*/main.py(N); do
        sed -i '' "s|__DIR__|${f:A:h}|g" "$f"
    done
    echo "created: ${PWD}/$id"
done
