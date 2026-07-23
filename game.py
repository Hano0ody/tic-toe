"""Core tic-tac-toe rules.

Deliberately free of Flask, sessions and I/O so the rules can be tested on
their own. Every derived fact (winner, over, draw) is computed from the board
rather than stored, so the state can never drift out of sync.
"""

EMPTY = " "

LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),             # diagonals
)


def opponent(mark):
    return "O" if mark == "X" else "X"


def winning_line(board):
    """The (a, b, c) line held by a single mark, or None.

    Returns the line itself rather than a bool so callers can highlight it.
    """
    return next(
        (line for line in LINES
         if board[line[0]] == board[line[1]] == board[line[2]] != EMPTY),
        None,
    )


class Game:
    def __init__(self, board=None, current="X"):
        self.board = list(board) if board else [EMPTY] * 9
        self.current = current

    @property
    def winning_line(self):
        return winning_line(self.board)

    @property
    def winner(self):
        line = self.winning_line
        return self.board[line[0]] if line else None

    @property
    def over(self):
        return self.winner is not None or EMPTY not in self.board

    @property
    def is_draw(self):
        return self.over and self.winner is None

    @property
    def available(self):
        return [i for i, mark in enumerate(self.board) if mark == EMPTY]

    def move(self, cell):
        """Play `cell` for the current mark. Returns True if it was legal."""
        if self.over or cell not in self.available:
            return False
        self.board[cell] = self.current
        if not self.over:
            self.current = opponent(self.current)
        return True
