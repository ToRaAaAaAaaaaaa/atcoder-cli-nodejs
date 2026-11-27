#!/bin/zsh
# usage: zsh abc.sh <contest-number>
#   例) zsh abc.sh 455  ->  abc455 を取得（中身は contest.sh に委譲。zsh abc.sh 5 -> abc005）
# ARC/AGC/AHC/ADT は contest.sh を直接どうぞ: zsh contest.sh arc 180
set -eu
exec zsh "${0:A:h}/contest.sh" abc "$1"
