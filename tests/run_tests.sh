#!/bin/sh
# Builds and runs the PC tests with gcc. Run from the tests/ folder.
set -e
F=../firmware
gcc -O2 -std=c99 -o /tmp/test_game_flow  test_game_flow.c  $F/othello_game.c $F/othello_ai.c $F/othello_rules.c
gcc -O2 -std=c99 -DAI_TUNING -o /tmp/test_ai_check test_ai_check.c $F/othello_ai.c $F/othello_rules.c
gcc -O2 -std=c99 -o /tmp/test_time_limit test_time_limit.c $F/othello_ai.c $F/othello_rules.c
echo "== game flow on a simulated board";        /tmp/test_game_flow | tail -1
echo "== alpha-beta vs plain minimax";           /tmp/test_ai_check
echo "== every difficulty level stays in time";  /tmp/test_time_limit
