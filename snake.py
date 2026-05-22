"""
Snake Game — Python Turtle
==========================
Controls:  Arrow Keys or WASD
Pause:     P
Quit:      Q or close the window

Requirements: Python 3.x  (turtle is in the standard library — no pip install needed)
Run:  python snake.py
"""

import turtle
import random
import time

# ── Constants ──────────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 600, 600
CELL = 20                      # grid cell size in pixels
COLS = WIDTH  // CELL
ROWS = HEIGHT // CELL
INIT_SPEED = 0.13              # seconds between ticks (lower = faster)
SPEED_STEP = 0.008             # how much faster each level
MIN_SPEED  = 0.045
SCORE_PER_FOOD = 10

# ── Colors ─────────────────────────────────────────────────────────────────────
BG_COLOR      = "#0a0f0a"
GRID_COLOR    = "#0d1a0d"
HEAD_COLOR    = "#aaffbb"
BODY_COLOR    = "#00cc44"
TAIL_COLOR    = "#004d1a"
FOOD_COLOR    = "#ff2244"
TEXT_COLOR    = "#00ff41"
OVERLAY_COLOR = "#1a001a"

# ── Helpers ────────────────────────────────────────────────────────────────────
def grid_to_px(gx, gy):
    """Convert grid coords to pixel coords (centre of cell)."""
    px = -WIDTH  // 2 + gx * CELL + CELL // 2
    py =  HEIGHT // 2 - gy * CELL - CELL // 2
    return px, py

def draw_square(pen, gx, gy, color, size=CELL - 2):
    px, py = grid_to_px(gx, gy)
    pen.goto(px - size // 2, py - size // 2)
    pen.color(color)
    pen.begin_fill()
    for _ in range(4):
        pen.forward(size)
        pen.left(90)
    pen.end_fill()


# ── Game class ─────────────────────────────────────────────────────────────────
class SnakeGame:
    def __init__(self):
        self._setup_screen()
        self._setup_pens()
        self._bind_keys()
        self.high_score = 0
        self._show_start_screen()

    # ── Screen / window ────────────────────────────────────────────────────────
    def _setup_screen(self):
        self.screen = turtle.Screen()
        self.screen.title("SNAKE")
        self.screen.bgcolor(BG_COLOR)
        self.screen.setup(WIDTH + 4, HEIGHT + 60)   # +60 for HUD bar
        self.screen.tracer(0)                        # manual refresh only

    # ── Turtle pens ────────────────────────────────────────────────────────────
    def _setup_pens(self):
        def pen():
            t = turtle.Turtle()
            t.hideturtle()
            t.penup()
            t.speed(0)
            return t

        self.grid_pen    = pen()
        self.snake_pen   = pen()
        self.food_pen    = pen()
        self.hud_pen     = pen()
        self.overlay_pen = pen()

    # ── Key bindings ───────────────────────────────────────────────────────────
    def _bind_keys(self):
        s = self.screen
        for key, fn in [
            ("Up",    lambda: self._set_dir(0, -1)),
            ("Down",  lambda: self._set_dir(0,  1)),
            ("Left",  lambda: self._set_dir(-1, 0)),
            ("Right", lambda: self._set_dir(1,  0)),
            ("w",     lambda: self._set_dir(0, -1)),
            ("s",     lambda: self._set_dir(0,  1)),
            ("a",     lambda: self._set_dir(-1, 0)),
            ("d",     lambda: self._set_dir(1,  0)),
            ("p",     self._toggle_pause),
            ("q",     self.screen.bye),
        ]:
            s.onkeypress(fn, key)
        s.listen()

    def _set_dir(self, dx, dy):
        # Prevent 180° reversal
        if (dx, dy) != (-self.dx, -self.dy):
            self.next_dx, self.next_dy = dx, dy

    def _toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        if self.paused:
            self._draw_overlay("PAUSED", "Press P to continue")
        else:
            self.overlay_pen.clear()
            self._draw_hud()

    # ── Initialise / reset game state ──────────────────────────────────────────
    def _init_state(self):
        mid = COLS // 2
        self.snake  = [(mid, ROWS // 2), (mid - 1, ROWS // 2), (mid - 2, ROWS // 2)]
        self.dx, self.dy         = 1, 0
        self.next_dx, self.next_dy = 1, 0
        self.score   = 0
        self.level   = 1
        self.speed   = INIT_SPEED
        self.running = True
        self.paused  = False
        self._place_food()

    def _place_food(self):
        occupied = set(self.snake)
        while True:
            pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
            if pos not in occupied:
                self.food = pos
                break

    # ── Drawing ────────────────────────────────────────────────────────────────
    def _draw_grid(self):
        p = self.grid_pen
        p.clear()
        p.color(GRID_COLOR)
        p.pensize(1)
        # Vertical lines
        for col in range(COLS + 1):
            x = -WIDTH // 2 + col * CELL
            p.goto(x, -HEIGHT // 2)
            p.pendown()
            p.goto(x,  HEIGHT // 2)
            p.penup()
        # Horizontal lines
        for row in range(ROWS + 1):
            y = HEIGHT // 2 - row * CELL
            p.goto(-WIDTH // 2, y)
            p.pendown()
            p.goto( WIDTH // 2, y)
            p.penup()

    def _draw_snake(self):
        p = self.snake_pen
        p.clear()
        length = len(self.snake)
        for i, (gx, gy) in enumerate(self.snake):
            if i == 0:
                color = HEAD_COLOR
                size  = CELL - 1
            else:
                ratio = i / length
                # Interpolate BODY → TAIL
                g = int(0xcc + (0x1a - 0xcc) * ratio)
                b = int(0x44 + (0x1a - 0x44) * ratio)
                color = f"#00{g:02x}{b:02x}"
                size  = CELL - 3
            draw_square(p, gx, gy, color, size)

    def _draw_food(self):
        p = self.food_pen
        p.clear()
        draw_square(p, self.food[0], self.food[1], FOOD_COLOR, CELL - 4)

    def _draw_hud(self):
        p = self.hud_pen
        p.clear()
        p.color(TEXT_COLOR)
        p.goto(0, HEIGHT // 2 + 12)
        p.write(
            f"SCORE: {self.score}    HIGH: {self.high_score}    LEVEL: {self.level}",
            align="center",
            font=("Courier", 13, "bold"),
        )

    def _draw_overlay(self, title, subtitle="", score_line=""):
        p = self.overlay_pen
        p.clear()
        # Semi-transparent box
        p.color("#0a0a0a")
        p.goto(-180, 100)
        p.begin_fill()
        for w, h in [(360, 0), (0, -200), (-360, 0), (0, 200)]:
            p.goto(p.xcor() + w, p.ycor() + h)
        p.end_fill()

        p.color(TEXT_COLOR)
        p.goto(0, 55)
        p.write(title, align="center", font=("Courier", 32, "bold"))
        if score_line:
            p.goto(0, 10)
            p.write(score_line, align="center", font=("Courier", 16, "normal"))
        p.goto(0, -30)
        p.write(subtitle, align="center", font=("Courier", 13, "normal"))
        p.goto(0, -65)
        p.write("Q — quit", align="center", font=("Courier", 11, "normal"))

    def _render(self):
        self._draw_snake()
        self._draw_food()
        self._draw_hud()
        self.screen.update()

    # ── Screens ────────────────────────────────────────────────────────────────
    def _show_start_screen(self):
        self._draw_grid()
        self._draw_overlay(
            "SNAKE",
            "Arrow Keys / WASD to move  |  P to pause",
            "Press any arrow key to start",
        )
        self.screen.update()
        # Wait for first keypress to begin
        self.running = False
        self.paused  = False
        self.snake   = []
        self.food    = (0, 0)
        self.score   = 0
        self.level   = 1
        self.dx = self.dy = self.next_dx = self.next_dy = 0

        # Override directional keys to also start game
        def start_and_move(dx, dy):
            if not self.running:
                self.overlay_pen.clear()
                self._init_state()
                self.next_dx, self.next_dy = dx, dy
                self._game_loop()
            else:
                self._set_dir(dx, dy)

        self.screen.onkeypress(lambda: start_and_move(0, -1), "Up")
        self.screen.onkeypress(lambda: start_and_move(0,  1), "Down")
        self.screen.onkeypress(lambda: start_and_move(-1, 0), "Left")
        self.screen.onkeypress(lambda: start_and_move(1,  0), "Right")
        self.screen.onkeypress(lambda: start_and_move(0, -1), "w")
        self.screen.onkeypress(lambda: start_and_move(0,  1), "s")
        self.screen.onkeypress(lambda: start_and_move(-1, 0), "a")
        self.screen.onkeypress(lambda: start_and_move(1,  0), "d")
        self.screen.listen()

    def _show_game_over(self):
        self._draw_overlay(
            "GAME OVER",
            "Press any arrow key to restart  |  Q to quit",
            f"Score: {self.score}    High: {self.high_score}",
        )
        self.screen.update()

        def restart_and_move(dx, dy):
            self.overlay_pen.clear()
            self._init_state()
            self.next_dx, self.next_dy = dx, dy
            self._game_loop()

        self.screen.onkeypress(lambda: restart_and_move(0, -1), "Up")
        self.screen.onkeypress(lambda: restart_and_move(0,  1), "Down")
        self.screen.onkeypress(lambda: restart_and_move(-1, 0), "Left")
        self.screen.onkeypress(lambda: restart_and_move(1,  0), "Right")
        self.screen.onkeypress(lambda: restart_and_move(0, -1), "w")
        self.screen.onkeypress(lambda: restart_and_move(0,  1), "s")
        self.screen.onkeypress(lambda: restart_and_move(-1, 0), "a")
        self.screen.onkeypress(lambda: restart_and_move(1,  0), "d")
        self.screen.listen()

    # ── Core loop ──────────────────────────────────────────────────────────────
    def _game_loop(self):
        while self.running:
            if self.paused:
                time.sleep(0.05)
                self.screen.update()
                continue

            tick_start = time.time()

            # Apply buffered direction
            self.dx, self.dy = self.next_dx, self.next_dy

            # Move head
            hx = self.snake[0][0] + self.dx
            hy = self.snake[0][1] + self.dy

            # Wall collision
            if not (0 <= hx < COLS and 0 <= hy < ROWS):
                break

            # Self collision
            if (hx, hy) in self.snake:
                break

            self.snake.insert(0, (hx, hy))

            if (hx, hy) == self.food:
                self.score += SCORE_PER_FOOD * self.level
                if self.score > self.high_score:
                    self.high_score = self.score
                # Level up every 5 foods eaten
                if len(self.snake) % 5 == 0:
                    self.level += 1
                    self.speed = max(MIN_SPEED, self.speed - SPEED_STEP)
                self._place_food()
            else:
                self.snake.pop()

            self._render()

            elapsed = time.time() - tick_start
            sleep_t = max(0, self.speed - elapsed)
            time.sleep(sleep_t)

        # Game over
        self.running = False
        self._draw_snake()          # show final position
        self.screen.update()
        time.sleep(0.4)
        self._show_game_over()

    # ── Entry point ────────────────────────────────────────────────────────────
    def run(self):
        turtle.mainloop()


# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    game = SnakeGame()
    game.run()
