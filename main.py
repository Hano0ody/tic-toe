from flask import Flask, redirect, render_template, request, session, url_for

from bot import LEVEL_BLURBS, LEVELS, choose_move
from game import Game, opponent

app = Flask(__name__)
app.secret_key = "tic-tac-toe"  # public repo, so no point pretending it's secret

NO_WINS = {"X": 0, "O": 0, "draw": 0}


def human_mark():
    return session.get("human", "X")


def current_mode():
    return session.get("mode", "bot")


def current_level():
    return session.get("level", "medium")


# The whole game is nine characters, so it lives in the signed session cookie.
# Nothing is stored on the server, so two people can play at once and neither
# can see the other's board.


def load():
    return Game(session.get("board"), session.get("current", "X"))


def save(game, fresh):
    session["board"], session["current"] = game.board, game.current
    session["fresh"] = list(fresh)


def start_new_game():
    """A reset builds a fresh game rather than patching the old one.

    If you're set to play O, the bot opens as X before the page is shown.
    """
    game, fresh = Game(), []
    if current_mode() == "bot" and human_mark() != game.current:
        reply = choose_move(game.board, opponent(human_mark()), current_level())
        if game.move(reply):
            fresh.append(reply)
    save(game, fresh)
    session.pop("counted", None)


def score():
    return dict(session.get("score") or NO_WINS)


def count_result(game):
    """Record a finished game once, however often the page is reloaded."""
    if game.over and not session.get("counted"):
        tally = score()
        tally["draw" if game.is_draw else game.winner] += 1
        session["score"], session["counted"] = tally, True


def status(game, mode):
    """What the player needs to know this turn, in their own terms."""
    if game.is_draw:
        return "Draw"
    if mode == "human":
        return f"{game.winner} wins" if game.winner else f"{game.current} to move"
    if game.winner:
        return "You win" if game.winner == human_mark() else "Bot wins"
    return "Your move" if game.current == human_mark() else "Bot's move"


@app.route("/")
def index():
    game, mode, human = load(), current_mode(), human_mark()
    return render_template(
        "index.html",
        game=game,
        mode=mode,
        human=human,
        level=current_level(),
        levels=LEVELS,
        blurbs=LEVEL_BLURBS,
        status=status(game, mode),
        win=game.winning_line or (),
        score=score(),
        labels={human: "You", opponent(human): "Bot"} if mode == "bot"
               else {"X": "Player X", "O": "Player O"},
        # Only cells played since the last render animate in, so a refresh
        # does not redraw marks that were already on the board.
        fresh=session.pop("fresh", []),
    )


@app.route("/move", methods=["POST"])
def move():
    game, mode, fresh = load(), current_mode(), []
    cell = request.form.get("cell", "")

    if cell.isdigit() and not (mode == "bot" and game.current != human_mark()):
        if game.move(int(cell)):
            fresh.append(int(cell))
        if mode == "bot" and not game.over:
            reply = choose_move(game.board, opponent(human_mark()), current_level())
            if game.move(reply):
                fresh.append(reply)

    save(game, fresh)
    count_result(game)
    return redirect(url_for("index"))


@app.route("/new", methods=["POST"])
def new():
    start_new_game()
    return redirect(url_for("index"))


@app.route("/settings", methods=["POST"])
def settings():
    mode = request.form.get("mode")
    side = request.form.get("side")
    level = request.form.get("level")

    # Changing who plays who mid-game would leave a board that belongs to
    # nobody, so either one starts a fresh game.
    changed = False
    if mode in ("human", "bot") and mode != current_mode():
        session["mode"], changed = mode, True
    if side in ("X", "O") and side != human_mark():
        session["human"], changed = side, True
    if changed:
        start_new_game()

    if level in LEVELS:
        session["level"] = level
    return redirect(url_for("index"))


@app.route("/score/reset", methods=["POST"])
def reset_score():
    session["score"] = dict(NO_WINS)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
