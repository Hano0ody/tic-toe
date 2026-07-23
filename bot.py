"""The computer opponent.

One algorithm covers all three levels: minimax solves the position exactly,
and the difficulty is simply how often the bot bothers to use it.
"""

import random
from functools import lru_cache

from game import EMPTY, opponent, winning_line

# Probability that the bot plays the optimal move on any given turn.
LEVELS = {"easy": 0.0, "medium": 0.50, "impossible": 1.0}

LEVEL_BLURBS = {
    "easy": "plays at random",
    "medium": "sharp, but slips",
    "impossible": "solved · never loses",
}


def _place(board, i, mark):
    return board[:i] + (mark,) + board[i + 1:]


def choose_move(board, mark, level="medium"):
    """Pick a cell for `mark`, or None if the board is full."""
    free = [i for i, cell in enumerate(board) if cell == EMPTY]
    if not free:
        return None
    if random.random() >= LEVELS.get(level, LEVELS["medium"]):
        return random.choice(free)

    board = tuple(board)
    scored = [(_score(_place(board, i, mark), opponent(mark), mark), i) for i in free]
    best = max(score for score, _ in scored)
    return random.choice([i for score, i in scored if score == best])


@lru_cache(maxsize=None)
def _score(board, turn, bot_mark):
    """Value of `board` to `bot_mark`, assuming perfect play by both sides."""
    line = winning_line(board)
    if line:
        depth = 9 - board.count(EMPTY)
        return 10 - depth if board[line[0]] == bot_mark else depth - 10
    if EMPTY not in board:
        return 0

    scores = [_score(_place(board, i, turn), opponent(turn), bot_mark)
              for i, cell in enumerate(board) if cell == EMPTY]
    return max(scores) if turn == bot_mark else min(scores)
