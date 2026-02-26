"""Mini jeu de plateforme inspiré de l'univers Mario (sans assets externes).

Lancer:
    python3 mario_game.py

Contrôles:
    ← / → : se déplacer
    Espace : sauter
    R : recommencer après victoire/défaite
"""

from __future__ import annotations

import random
import tkinter as tk


WIDTH = 960
HEIGHT = 540
GROUND_Y = 470
GRAVITY = 1.0
MOVE_SPEED = 6
JUMP_SPEED = -18


class MarioGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Super Python Mario")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#5ecbff", highlightthickness=0)
        self.canvas.pack()

        self.left_pressed = False
        self.right_pressed = False
        self.game_over = False
        self.victory = False

        self.platforms: list[tuple[float, float, float, float]] = []
        self.coins: list[int] = []
        self.enemies: list[dict[str, float | int]] = []

        self.score = 0
        self.total_coins = 0
        self.player_vx = 0.0
        self.player_vy = 0.0
        self.on_ground = False

        self._bind_keys()
        self._build_level()
        self._loop()

    def _bind_keys(self) -> None:
        self.root.bind("<KeyPress-Left>", lambda _e: self._set_left(True))
        self.root.bind("<KeyRelease-Left>", lambda _e: self._set_left(False))
        self.root.bind("<KeyPress-Right>", lambda _e: self._set_right(True))
        self.root.bind("<KeyRelease-Right>", lambda _e: self._set_right(False))
        self.root.bind("<KeyPress-space>", self._jump)
        self.root.bind("<KeyPress-r>", self._restart)
        self.root.bind("<KeyPress-R>", self._restart)

    def _set_left(self, value: bool) -> None:
        self.left_pressed = value

    def _set_right(self, value: bool) -> None:
        self.right_pressed = value

    def _build_level(self) -> None:
        self.canvas.delete("all")
        self._draw_background()

        # Sol principal
        self.platforms = [(0, GROUND_Y, WIDTH, HEIGHT)]

        # Plateformes secondaires
        self.platforms.extend(
            [
                (150, 390, 300, 420),
                (380, 330, 540, 360),
                (620, 280, 790, 310),
                (460, 210, 610, 240),
            ]
        )

        for x1, y1, x2, y2 in self.platforms:
            self.canvas.create_rectangle(x1, y1, x2, y2, fill="#9b5a2e", outline="#6f3f1f", width=3)

        # Drapeau d'arrivée
        self.flag_x = 890
        self.flag = self.canvas.create_rectangle(self.flag_x, 160, self.flag_x + 10, GROUND_Y, fill="#f5f5f5", outline="")
        self.flag_banner = self.canvas.create_polygon(
            self.flag_x + 10,
            170,
            self.flag_x + 90,
            200,
            self.flag_x + 10,
            230,
            fill="#2ecc71",
            outline="#24a35a",
            width=2,
        )

        # Joueur (Mario simplifié)
        self.player = self.canvas.create_rectangle(40, 420, 80, 470, fill="#e53935", outline="#aa1f1b", width=2)
        self.player_hat = self.canvas.create_rectangle(36, 408, 84, 422, fill="#bf1f1c", outline="")

        # Pièces
        self.coins = []
        coin_positions = [(210, 360), (430, 300), (520, 180), (700, 250), (760, 250), (680, 440)]
        for x, y in coin_positions:
            coin = self.canvas.create_oval(x, y, x + 24, y + 24, fill="#ffdc35", outline="#f5b100", width=3)
            self.coins.append(coin)
        self.total_coins = len(self.coins)

        # Ennemis
        self.enemies = []
        for x, y, min_x, max_x, speed in [
            (280, 442, 180, 340, 2.0),
            (650, 252, 620, 770, 1.7),
            (500, 442, 430, 610, 2.2),
        ]:
            enemy_id = self.canvas.create_oval(x, y, x + 30, y + 28, fill="#8d6e63", outline="#5d4037", width=2)
            eye = self.canvas.create_oval(x + 6, y + 8, x + 10, y + 12, fill="white", outline="")
            self.enemies.append({"body": enemy_id, "eye": eye, "vx": speed, "min_x": min_x, "max_x": max_x})

        self.score = 0
        self.player_vx = 0
        self.player_vy = 0
        self.game_over = False
        self.victory = False
        self.on_ground = False

        self.hud = self.canvas.create_text(
            20,
            20,
            anchor="nw",
            text=self._hud_text(),
            font=("Helvetica", 16, "bold"),
            fill="white",
        )

        self.message = self.canvas.create_text(
            WIDTH // 2,
            70,
            text="",
            font=("Helvetica", 22, "bold"),
            fill="#fff8dc",
        )

    def _draw_background(self) -> None:
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#5ecbff", outline="")

        for x in range(50, WIDTH, 220):
            self.canvas.create_oval(x, 40, x + 120, 95, fill="white", outline="")
            self.canvas.create_oval(x + 70, 20, x + 180, 90, fill="white", outline="")

        for x in range(0, WIDTH, 180):
            peak_height = random.randint(70, 140)
            self.canvas.create_polygon(
                x,
                GROUND_Y,
                x + 90,
                GROUND_Y - peak_height,
                x + 180,
                GROUND_Y,
                fill="#4caf50",
                outline="#2e7d32",
            )

    def _hud_text(self) -> str:
        return f"Pièces: {self.score}/{self.total_coins}"

    def _restart(self, _event: tk.Event | None = None) -> None:
        self._build_level()

    def _jump(self, _event: tk.Event) -> None:
        if self.game_over:
            return
        if self.on_ground:
            self.player_vy = JUMP_SPEED
            self.on_ground = False

    def _player_bbox(self) -> tuple[float, float, float, float]:
        return tuple(self.canvas.coords(self.player))  # type: ignore[return-value]

    def _move_player(self) -> None:
        if self.game_over:
            return

        self.player_vx = 0
        if self.left_pressed:
            self.player_vx -= MOVE_SPEED
        if self.right_pressed:
            self.player_vx += MOVE_SPEED

        self.player_vy += GRAVITY

        px1, py1, px2, py2 = self._player_bbox()

        # Déplacement horizontal + collision murs/plateformes
        next_x1 = px1 + self.player_vx
        next_x2 = px2 + self.player_vx
        if next_x1 < 0:
            self.player_vx = -px1
        elif next_x2 > WIDTH:
            self.player_vx = WIDTH - px2

        self.canvas.move(self.player, self.player_vx, 0)
        self.canvas.move(self.player_hat, self.player_vx, 0)

        # Déplacement vertical + collisions plateformes
        self.on_ground = False
        self.canvas.move(self.player, 0, self.player_vy)
        self.canvas.move(self.player_hat, 0, self.player_vy)

        px1, py1, px2, py2 = self._player_bbox()
        for x1, y1, x2, y2 in self.platforms:
            overlap_x = px2 > x1 and px1 < x2
            falling_onto = self.player_vy >= 0 and py2 >= y1 and py1 < y1
            hitting_bottom = self.player_vy < 0 and py1 <= y2 and py2 > y2

            if overlap_x and falling_onto:
                diff = y1 - py2
                self.canvas.move(self.player, 0, diff)
                self.canvas.move(self.player_hat, 0, diff)
                self.player_vy = 0
                self.on_ground = True
                px1, py1, px2, py2 = self._player_bbox()
            elif overlap_x and hitting_bottom:
                diff = y2 - py1
                self.canvas.move(self.player, 0, diff)
                self.canvas.move(self.player_hat, 0, diff)
                self.player_vy = 1
                px1, py1, px2, py2 = self._player_bbox()

        if py1 > HEIGHT + 60:
            self._set_game_over(False)

    def _move_enemies(self) -> None:
        if self.game_over:
            return

        for enemy in self.enemies:
            body_id = int(enemy["body"])
            eye_id = int(enemy["eye"])
            vx = float(enemy["vx"])
            min_x = float(enemy["min_x"])
            max_x = float(enemy["max_x"])

            x1, _y1, x2, _y2 = self.canvas.coords(body_id)
            if x1 + vx < min_x or x2 + vx > max_x:
                vx = -vx
                enemy["vx"] = vx

            self.canvas.move(body_id, vx, 0)
            self.canvas.move(eye_id, vx, 0)

    def _check_coin_pickup(self) -> None:
        px1, py1, px2, py2 = self._player_bbox()
        remaining: list[int] = []

        for coin in self.coins:
            cx1, cy1, cx2, cy2 = self.canvas.coords(coin)
            if px2 > cx1 and px1 < cx2 and py2 > cy1 and py1 < cy2:
                self.canvas.delete(coin)
                self.score += 1
                self.canvas.itemconfigure(self.hud, text=self._hud_text())
            else:
                remaining.append(coin)

        self.coins = remaining

    def _check_enemy_collision(self) -> None:
        px1, py1, px2, py2 = self._player_bbox()

        for enemy in self.enemies:
            ex1, ey1, ex2, ey2 = self.canvas.coords(int(enemy["body"]))
            overlap = px2 > ex1 and px1 < ex2 and py2 > ey1 and py1 < ey2
            if not overlap:
                continue

            # Si Mario tombe sur l'ennemi, il l'écrase
            if self.player_vy > 2 and py2 - ey1 < 18:
                self.canvas.delete(int(enemy["body"]))
                self.canvas.delete(int(enemy["eye"]))
                self.enemies.remove(enemy)
                self.player_vy = -10
                return

            # Sinon collision mortelle
            self._set_game_over(False)
            return

    def _check_victory(self) -> None:
        if self.game_over:
            return

        px1, py1, px2, py2 = self._player_bbox()
        fx1, fy1, fx2, fy2 = self.canvas.coords(self.flag)

        touches_flag = px2 > fx1 and px1 < fx2 + 80 and py2 > fy1 and py1 < fy2
        if touches_flag and self.score == self.total_coins:
            self._set_game_over(True)

    def _set_game_over(self, won: bool) -> None:
        self.game_over = True
        self.victory = won
        if won:
            text = "Bravo ! Tu as gagné 🍄\nAppuie sur R pour rejouer"
            color = "#d7ffb8"
        else:
            text = "Perdu ! Essaie encore 👾\nAppuie sur R pour recommencer"
            color = "#ffd0d0"
        self.canvas.itemconfigure(self.message, text=text, fill=color)

    def _loop(self) -> None:
        self._move_player()
        self._move_enemies()
        self._check_coin_pickup()
        self._check_enemy_collision()
        self._check_victory()

        if not self.game_over and self.score < self.total_coins:
            self.canvas.itemconfigure(self.message, text="Ramasse toutes les pièces puis touche le drapeau !")
        elif not self.game_over:
            self.canvas.itemconfigure(self.message, text="Super ! Va au drapeau pour finir le niveau")

        self.root.after(16, self._loop)


def main() -> None:
    root = tk.Tk()
    root.resizable(False, False)
    MarioGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
