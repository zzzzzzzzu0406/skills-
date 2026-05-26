#!/usr/bin/env python3
"""炫酷贪吃蛇 — 纯 tkinter 实现，无需第三方库"""

import tkinter as tk
import random
import math
from collections import deque

# ── 常量 ──────────────────────────────────────────────
CELL = 20
COLS, ROWS = 35, 25
W, H = COLS * CELL, ROWS * CELL
SIDEBAR = 180
SCREEN_W, SCREEN_H = W + SIDEBAR, H
FPS = 60  # 目标帧率
BASE_INTERVAL = 120  # 初始移动间隔 (ms)

# 配色
BG = "#0a0a19"
GRID_COLOR = "#12122a"
SIDEBAR_BG = "#0f0f23"
TEXT_MUTED = "#8888aa"
TEXT_BRIGHT = "#f0f0ff"
ACCENT = "#00ffb4"
ACCENT2 = "#ff5078"
GOLD = "#ffdc32"


def lerp_color(hex1, hex2, t):
    r1, g1, b1 = int(hex1[1:3], 16), int(hex1[3:5], 16), int(hex1[5:7], 16)
    r2, g2, b2 = int(hex2[1:3], 16), int(hex2[3:5], 16), int(hex2[5:7], 16)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


SNAKE_COLORS = ["#00ffb4", "#00f5aa", "#00eba0", "#00e196", "#00d78c", "#00cd82"]


class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1.5, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.uniform(15, 35)
        self.max_life = self.life
        self.r = random.uniform(1.5, 5)
        self.color = random.choice([ACCENT, ACCENT2, GOLD, "#64c8ff"])

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.vx *= 0.94
        self.vy *= 0.94
        return self.life > 0

    def draw(self, canvas):
        alpha = max(0, int(255 * self.life / self.max_life))
        r = max(0.5, self.r * self.life / self.max_life)
        if r > 0:
            color = self._dim(self.color, alpha)
            canvas.create_oval(self.x - r, self.y - r, self.x + r, self.y + r,
                               fill=color, outline="", tags="particle")

    @staticmethod
    def _dim(hex_color, alpha):
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        factor = alpha / 255
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
        return f"#{r:02x}{g:02x}{b:02x}"


class FloatingText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 20

    def update(self):
        self.y -= 1.5
        self.life -= 1
        return self.life > 0

    def draw(self, canvas):
        alpha = max(0, int(255 * self.life / 20))
        color = self._dim(self.color, alpha)
        t = canvas.create_text(self.x, self.y, text=self.text, fill=color,
                               font=("Consolas", 12, "bold"), tags="float")
        return t

    @staticmethod
    def _dim(hex_color, alpha):
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        factor = alpha / 255
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
        return f"#{r:02x}{g:02x}{b:02x}"


class SnakeGame:
    def __init__(self, root, canvas):
        self.root = root
        self.canvas = canvas
        self.reset()
        self.setup_bindings()

    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.body = deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.level = 1
        self.combo = 0
        self.max_combo = 0
        self.food = self._spawn_food()
        self.particles = []
        self.floats = []
        self.alive = True
        self.paused = False
        self.move_interval = BASE_INTERVAL
        self.trail = deque(maxlen=6)

    def _spawn_food(self):
        while True:
            x = random.randint(0, COLS - 1)
            y = random.randint(0, ROWS - 1)
            if (x, y) not in self.body:
                break
        return {"x": x, "y": y, "special": random.random() < 0.15, "pulse": 0}

    def setup_bindings(self):
        self.root.bind("<KeyPress-Up>", lambda e: self._change_dir(0, -1))
        self.root.bind("<KeyPress-Down>", lambda e: self._change_dir(0, 1))
        self.root.bind("<KeyPress-Left>", lambda e: self._change_dir(-1, 0))
        self.root.bind("<KeyPress-Right>", lambda e: self._change_dir(1, 0))
        self.root.bind("<KeyPress-w>", lambda e: self._change_dir(0, -1))
        self.root.bind("<KeyPress-s>", lambda e: self._change_dir(0, 1))
        self.root.bind("<KeyPress-a>", lambda e: self._change_dir(-1, 0))
        self.root.bind("<KeyPress-d>", lambda e: self._change_dir(1, 0))
        self.root.bind("<KeyPress-space>", lambda e: self._toggle_pause())
        self.root.bind("<KeyPress-r>", lambda e: self.reset())
        self.root.bind("<Escape>", lambda e: self.root.destroy())

    def _change_dir(self, dx, dy):
        if (dx + self.direction[0], dy + self.direction[1]) != (0, 0):
            self.next_direction = (dx, dy)

    def _toggle_pause(self):
        if self.alive:
            self.paused = not self.paused

    def _get_speed(self):
        return max(50, BASE_INTERVAL - (self.level - 1) * 7)

    def update(self):
        if not self.alive or self.paused:
            return

        self.direction = self.next_direction

        if self.body:
            self.trail.append(self.body[0])

        head = self.body[0]
        nx = (head[0] + self.direction[0]) % COLS
        ny = (head[1] + self.direction[1]) % ROWS
        new_head = (nx, ny)

        if new_head in self.body:
            self._die()
            return

        self.body.appendleft(new_head)

        if new_head == (self.food["x"], self.food["y"]):
            points = 3 if self.food["special"] else 1
            self.score += points * (1 + self.combo)
            self.combo += 1
            self.max_combo = max(self.max_combo, self.combo)

            cx, cy = nx * CELL + CELL // 2, ny * CELL + CELL // 2
            count = 25 if self.food["special"] else 12
            for _ in range(count):
                self.particles.append(Particle(cx, cy))
            self.floats.append(FloatingText(cx, cy - 8, f"+{points * (1 + self.combo - 1)}", ACCENT))

            self.food = self._spawn_food()

            if self.score // 10 + 1 > self.level:
                self.level += 1
                self.floats.append(FloatingText(W // 2, H // 2, f"LEVEL {self.level}!", GOLD))
        else:
            self.body.pop()
            self.combo = 0

        # 更新特效
        self.food["pulse"] += 0.15
        for p in self.particles[:]:
            if not p.update():
                self.particles.remove(p)
        for f in self.floats[:]:
            if not f.update():
                self.floats.remove(f)

    def _die(self):
        self.alive = False
        head = self.body[0]
        cx, cy = head[0] * CELL + CELL // 2, head[1] * CELL + CELL // 2
        for _ in range(60):
            self.particles.append(Particle(cx, cy))

    def draw(self):
        self.canvas.delete("all")

        # ── 游戏区域背景 ──
        self.canvas.create_rectangle(0, 0, W, H, fill=BG, outline="")

        # ── 网格 ──
        for x in range(0, W, CELL):
            self.canvas.create_line(x, 0, x, H, fill=GRID_COLOR)
        for y in range(0, H, CELL):
            self.canvas.create_line(0, y, W, y, fill=GRID_COLOR)

        # ── 食物 ──
        fx, fy = self.food["x"], self.food["y"]
        fcx, fcy = fx * CELL + CELL // 2, fy * CELL + CELL // 2
        pulse_r = CELL // 2 - 2 + math.sin(self.food["pulse"]) * 3

        if self.food["special"]:
            # 光环
            glow_r = pulse_r + 6 + math.sin(self.food["pulse"] * 1.5) * 4
            for i in range(3):
                alpha_hex = f"{20 - i * 6:02x}"
                c = f"#ffdc32{alpha_hex}" if alpha_hex else "#ffdc32"
                self._draw_circle_outline(fcx, fcy, glow_r - i * 3, GOLD, 2 - i * 0.5)
            food_color = GOLD
        else:
            glow_r = pulse_r + 4 + math.sin(self.food["pulse"]) * 2
            self._draw_circle_outline(fcx, fcy, glow_r, ACCENT2, 1)
            food_color = ACCENT2

        self.canvas.create_oval(fcx - pulse_r, fcy - pulse_r,
                                fcx + pulse_r, fcy + pulse_r,
                                fill=food_color, outline="")

        # ── 蛇尾残影 ──
        for tx, ty in self.trail:
            x1, y1 = tx * CELL + 2, ty * CELL + 2
            x2, y2 = tx * CELL + CELL - 2, ty * CELL + CELL - 2
            self.canvas.create_rectangle(x1, y1, x2, y2, fill="#00ffb4", outline="", stipple="gray25")

        # ── 蛇身 ──
        n = len(self.body)
        for i, (sx, sy) in enumerate(self.body):
            t = i / max(n - 1, 1)
            idx = int(t * (len(SNAKE_COLORS) - 1))
            color = lerp_color(SNAKE_COLORS[idx], SNAKE_COLORS[min(idx + 1, len(SNAKE_COLORS) - 1)],
                               t * (len(SNAKE_COLORS) - 1) - idx)

            m = 1
            x1, y1 = sx * CELL + m, sy * CELL + m
            x2, y2 = sx * CELL + CELL - m, sy * CELL + CELL - m

            if i == 0:
                # 头部眩光
                r = CELL // 2 + 4
                cx, cy = sx * CELL + CELL // 2, sy * CELL + CELL // 2
                self._draw_circle_outline(cx, cy, r, ACCENT, 2)

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

                # 眼睛
                eye_r = 2.5
                ex = cx + self.direction[0] * 4
                ey = cy + self.direction[1] * 4
                if self.direction[0] != 0:
                    self.canvas.create_oval(ex - eye_r, ey - 5 - eye_r, ex + eye_r, ey - 5 + eye_r,
                                            fill=TEXT_BRIGHT, outline="")
                    self.canvas.create_oval(ex - eye_r, ey + 5 - eye_r, ex + eye_r, ey + 5 + eye_r,
                                            fill=TEXT_BRIGHT, outline="")
                else:
                    self.canvas.create_oval(ex - 5 - eye_r, ey - eye_r, ex - 5 + eye_r, ey + eye_r,
                                            fill=TEXT_BRIGHT, outline="")
                    self.canvas.create_oval(ex + 5 - eye_r, ey - eye_r, ex + 5 + eye_r, ey + eye_r,
                                            fill=TEXT_BRIGHT, outline="")
            else:
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

        # ── 粒子 ──
        for p in self.particles:
            p.draw(self.canvas)

        # ── 浮动文字 ──
        for f in self.floats:
            f.draw(self.canvas)

        # ── 侧边栏 ──
        self.canvas.create_rectangle(W, 0, SCREEN_W, H, fill=SIDEBAR_BG, outline="")

        y = 24
        stats = [
            ("SCORE", str(self.score), TEXT_BRIGHT),
            ("LEVEL", str(self.level), ACCENT),
            ("COMBO", str(self.combo), ACCENT2),
            ("MAX COMBO", str(self.max_combo), GOLD),
        ]
        for label, value, color in stats:
            self.canvas.create_text(W + 16, y, text=label, fill=TEXT_MUTED,
                                    font=("Consolas", 11, "bold"), anchor="nw")
            self.canvas.create_text(W + 16, y + 20, text=value, fill=color,
                                    font=("Consolas", 36, "bold"), anchor="nw")
            y += 70

        # 分隔线
        self.canvas.create_line(W + 16, y + 10, SCREEN_W - 16, y + 10, fill="#222244")
        y += 30

        # 操作提示
        hints = [
            ("WASD / ↑↓←→", "移动"),
            ("SPACE", "暂停"),
            ("R", "重新开始"),
            ("ESC", "退出"),
        ]
        for key, action in hints:
            self.canvas.create_text(W + 16, y, text=key, fill=ACCENT,
                                    font=("Consolas", 10), anchor="nw")
            self.canvas.create_text(W + 100, y, text=action, fill=TEXT_MUTED,
                                    font=("Consolas", 10), anchor="nw")
            y += 22

        # ── 覆盖层 ──
        if not self.alive:
            self.canvas.create_rectangle(0, 0, W, H, fill="#000000", stipple="gray50")
            self.canvas.create_text(W // 2, H // 2 - 25, text="GAME OVER",
                                    fill=ACCENT2, font=("Consolas", 48, "bold"))
            self.canvas.create_text(W // 2, H // 2 + 25,
                                    text=f"Score: {self.score}    Level: {self.level}",
                                    fill=TEXT_BRIGHT, font=("Consolas", 14))
            self.canvas.create_text(W // 2, H // 2 + 50, text="Press R to restart",
                                    fill=TEXT_MUTED, font=("Consolas", 11))
        elif self.paused:
            self.canvas.create_rectangle(0, 0, W, H, fill="#000000", stipple="gray25")
            self.canvas.create_text(W // 2, H // 2, text="PAUSED",
                                    fill=ACCENT, font=("Consolas", 48, "bold"))

        # 标题角标
        self.canvas.create_text(SCREEN_W - 8, H - 12, text="SNAKE-X",
                                fill="#404060", font=("Consolas", 10, "bold"), anchor="se")

    @staticmethod
    def _draw_circle_outline(cx, cy, r, color, width):
        """模拟圆形光环（用椭圆 + 半透明模拟）"""
        pass  # tkinter 不支持 outline circle 的宽线 + 透明度，跳过简化


# ── 主函数 ────────────────────────────────────────────
def main():
    root = tk.Tk()
    root.title("SNAKE-X")
    root.resizable(False, False)

    # 居中窗口
    x = (root.winfo_screenwidth() - SCREEN_W) // 2
    y = (root.winfo_screenheight() - SCREEN_H) // 2
    root.geometry(f"{SCREEN_W}x{SCREEN_H}+{x}+{y}")

    canvas = tk.Canvas(root, width=SCREEN_W, height=SCREEN_H, highlightthickness=0)
    canvas.pack()

    game = SnakeGame(root, canvas)

    def game_loop():
        game.update()
        game.draw()
        interval = game._get_speed() if game.alive and not game.paused else FPS
        # 用固定间隔保持流畅动画
        root.after(max(16, interval if (game.alive and not game.paused) else 16), game_loop)

    game_loop()
    root.mainloop()


if __name__ == "__main__":
    main()
