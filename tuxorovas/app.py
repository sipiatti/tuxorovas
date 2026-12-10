"""TuxoRovás pygame application: menu, maze, word guess, overlays, help."""
from __future__ import annotations

import argparse
import math
import os
import sys

import pygame

from . import __version__, art, theme
from .audio import Audio
from .engine import LEVELS, DOOR, START, WALL, Game, load_words
from .keyinput import disable_text_input, letter, typed_char
from .resources import font, icon_path, image, words_path
from .runes import LATIN, LOOKALIKES, TOKENS
from .storage import Store
from .texts import (CHART_TITLE, CREDIT, DIFF_INFO, DIFF_NAME, HELP_SECTIONS, KORONG_TEXT, KORONG_TITLE,
                    LOOK_TEXT, LOOK_TITLE, MSG, SUBTITLE)
from .ui import Button, IconButton, Particles, Snow, card, draw_background, mix, rainbow_title, text, wrap

W, H = theme.WIDTH, theme.HEIGHT
T = theme.TILE
VIEW = pygame.Rect(20, 20, 896, 512)          # 14 x 8 cells of 64 px
BAR = pygame.Rect(20, 548, 896, 156)          # collected stones
PANEL = pygame.Rect(936, 20, 324, 684)
ARROWS = {pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left", pygame.K_RIGHT: "right",
          pygame.K_KP8: "up", pygame.K_KP2: "down", pygame.K_KP4: "left", pygame.K_KP6: "right"}
MOVE_TIME = 0.11            # seconds per cell
REPEAT_DELAY = 0.2


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


class Scene:
    music: str | None = "menu"
    typing = False

    def __init__(self, app: "App"):
        self.app = app
        self.buttons: list[Button] = []
        self.t = 0.0

    def handle(self, event):
        for b in self.buttons:
            if b.handle(event):
                return True
        return False

    def update(self, dt):
        self.t += dt
        for b in self.buttons:
            b.update(dt)
        self.refresh_audio_buttons()

    def draw(self, surf):
        for b in self.buttons:
            b.draw(surf)

    def audio_buttons(self, positions, size=52):
        app = self.app
        out = [IconButton(positions[0], "icons/music.png", theme.BTN_MINT, app.toggle_music, size, "Zene (M)"),
               IconButton(positions[1], "icons/speaker.png", theme.BTN_BLUE, app.toggle_sfx, size, "Hangok (S)")]
        self.sound_btns = out
        self.buttons += out
        return out

    def refresh_audio_buttons(self):
        btns = getattr(self, "sound_btns", None)
        if not btns:
            return
        a = self.app.audio
        btns[0].icon = "icons/music_off.png" if a.music_muted else "icons/music.png"
        btns[0].colors = theme.BTN_GREY if a.music_muted else theme.BTN_MINT
        btns[1].icon = "icons/speaker_off.png" if a.sfx_muted else "icons/speaker.png"
        btns[1].colors = theme.BTN_GREY if a.sfx_muted else theme.BTN_BLUE


class MenuNav:
    """Keyboard focus for a column of buttons: arrows / Tab move, Enter / Space press the focused one."""

    PREV = (pygame.K_UP, pygame.K_LEFT)
    NEXT = (pygame.K_DOWN, pygame.K_RIGHT)

    def __init__(self, buttons, default: int = 0):
        self.buttons = buttons
        self.default = default
        self.focus: int | None = None

    def _show(self):
        for i, b in enumerate(self.buttons):
            b.hover = i == self.focus

    def move(self, d: int):
        n = len(self.buttons)
        start = self.default if self.focus is None else self.focus
        self.focus = start if self.focus is None and d else (start + d) % n
        if Button.on_hover:
            Button.on_hover()
        self._show()

    def draw(self, surf, t: float = 0.0):
        if self.focus is None or self.focus >= len(self.buttons):
            return
        b = self.buttons[self.focus]
        r = b.rect.move(0, -int(b._lift)).inflate(14, 14)
        r.h += 6
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        pygame.draw.rect(surf, mix(theme.TEXT, theme.WHITE, 0.15 * pulse), r, width=4, border_radius=b.radius + 7)

    def handle(self, event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.focus = None
            return False
        if event.type != pygame.KEYDOWN:
            return False
        if event.key in self.PREV or (event.key == pygame.K_TAB and event.mod & pygame.KMOD_SHIFT):
            self.move(-1)
            return True
        if event.key in self.NEXT or event.key == pygame.K_TAB:
            self.move(1)
            return True
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            b = self.buttons[self.default if self.focus is None else self.focus]
            if b.action and b.enabled:
                if Button.on_click:
                    Button.on_click()
                b.action()
            return True
        return False


class ConfirmDialog:
    """Modal yes / cancel card. "Cancel" has the keyboard focus by default."""

    def __init__(self, title: str, lines: list[str], on_yes, on_cancel, yes="Igen", no="Mégse"):
        self.title, self.lines = title, lines
        self.on_yes, self.on_cancel = on_yes, on_cancel
        self.t = 0.0
        y = 430
        self.buttons = [Button((W // 2 - 230, y, 210, 58), yes, theme.BTN_ORANGE, icon="icons/home.png",
                               action=on_yes),
                        Button((W // 2 + 20, y, 210, 58), no, theme.BTN_MINT, action=on_cancel)]
        self.nav = MenuNav(self.buttons, default=1)
        self.nav.focus = 1
        self.nav._show()

    def handle(self, event) -> bool:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.on_cancel()
            return True
        if self.nav.handle(event):
            return True
        for b in self.buttons:
            if b.handle(event):
                return True
        return True

    def update(self, dt):
        self.t += dt
        for b in self.buttons:
            b.update(dt)

    def draw(self, surf):
        veil(surf)
        box = pygame.Rect(W // 2 - 340, 170, 680, 360)
        card(surf, box, radius=30)
        rainbow_title(surf, self.title, 50, (W // 2, 218), self.t, wave=3)
        y = 290
        f = font(24, "bold")
        for line in self.lines:
            for part in wrap(line, f, box.w - 80):
                text(surf, part, 24, theme.TEXT, "bold", center=(W // 2, y))
                y += 32
        for b in self.buttons:
            b.draw(surf)
        self.nav.draw(surf, self.t)


def veil(surf, alpha=150):
    v = pygame.Surface((W, H), pygame.SRCALPHA)
    v.fill((70, 50, 110, alpha))
    surf.blit(v, (0, 0))


def stone_row(surf, tokens, center, size, gap=10, latin=True, rtl=False, label_size=None):
    """A row of stones (optionally right-to-left, as rovás is written) with their Latin letters."""
    toks = list(reversed(tokens)) if rtl else list(tokens)
    n = len(toks)
    total = n * size + (n - 1) * gap
    x = center[0] - total // 2
    for tok in toks:
        surf.blit(art.stone(tok, size), (x, center[1] - size // 2))
        if latin:
            art.latin_label(surf, tok, (x + size // 2, center[1] + size // 2 + 16), label_size or max(16, size // 4))
        x += size + gap


# ===================================================================== menu
class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.build()

    def build(self):
        app = self.app
        x, w = W // 2 - 200, 400
        y = 262
        self.buttons = []
        saved = app.store.saved
        if saved:
            self.buttons.append(Button((x, y, w, 54), f"Folytatás: {saved['level']}. szint "
                                       f"({DIFF_NAME[saved['difficulty']].lower()})", theme.BTN_MINT,
                                       icon="icons/arrow_right.png", size=24, action=app.continue_game))
            y += 64
        self.diff_btn = Button((x, y, w, 54), "", theme.BTN_BLUE, icon="icons/level.png", size=24,
                               action=self.flip_diff)
        self.new_btn = Button((x, y + 64, w, 54), "Új játék", theme.BTN_ORANGE, icon="icons/star.png", size=26,
                              action=lambda: app.new_game())
        self.buttons += [
            self.diff_btn, self.new_btn,
            Button((x, y + 128, w, 54), "Súgó és rovás ábécé", theme.BTN_PURPLE, icon="icons/question.png",
                   size=24, action=lambda: app.goto(HelpScene(app, self))),
            Button((x, y + 192, w, 54), "Kilépés", theme.BTN_GREY, size=24, action=app.quit),
        ]
        nav = list(self.buttons)
        self.audio_buttons([(46, H - 46), (108, H - 46)], 50)
        self.nav = MenuNav(nav)
        self._label_diff()

    def _label_diff(self):
        d = self.app.store.settings.get("difficulty", "easy")
        self.diff_btn.label = f"Nehézség: {DIFF_NAME[d]}"
        self.diff_btn.colors = theme.BTN_BLUE if d == "easy" else theme.BTN_PURPLE

    def flip_diff(self):
        s = self.app.store.settings
        s["difficulty"] = "hard" if s.get("difficulty", "easy") == "easy" else "easy"
        self.app.store.save()
        self._label_diff()

    def draw(self, surf):
        rainbow_title(surf, "TuxoRovás", 108, (W // 2, 112), self.t)
        text(surf, SUBTITLE, 26, theme.TEXT_SOFT, "bold", center=(W // 2, 196))
        # the word "rovás" in rovás, right to left, on floating stones
        toks = ["r", "o", "v", "aa", "s"]
        card(surf, (40, 250, 300, 250), radius=26)
        text(surf, "rovás", 30, theme.TEXT, "black", center=(190, 286))
        for i, tok in enumerate(reversed(toks)):
            bob = math.sin(self.t * 2.4 + i * 0.8) * 5
            x = 62 + i * 52
            surf.blit(art.stone(tok, 48), (x, 330 + bob))
            if self.app.store.settings.get("difficulty") == "easy":
                art.latin_label(surf, tok, (x + 24, 398 + bob), 18)
        text(surf, "← jobbról balra írjuk", 19, theme.TEXT_SOFT, "bold", center=(190, 450))
        bob = math.sin(self.t * 2.2) * 8
        img = image("penguins/wizard_stone.png", 250)
        surf.blit(img, img.get_rect(midbottom=(W - 180, 590 + bob)))
        super().draw(surf)
        self.nav.draw(surf, self.t)
        info = None
        if self.diff_btn.hover:
            info = DIFF_INFO[self.app.store.settings.get("difficulty", "easy")]
        elif self.new_btn.hover:
            info = "8 szint, szintenként eggyel több rováskővel (3-tól 10-ig)."
        if info:
            text(surf, info, 22, theme.TEXT, "bold", center=(W // 2, H - 26))
        text(surf, f"v{__version__}", 18, theme.TEXT_SOFT, "medium", midright=(W - 16, H - 20))

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.quit()
            return True
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            self.app.goto(HelpScene(self.app, self))
            return True
        if self.nav.handle(event):
            return True
        return super().handle(event)


# ===================================================================== play
class PlayScene(Scene):
    music = "game"

    def __init__(self, app, game: Game, resumed: bool = False):
        super().__init__(app)
        self.game = game
        self.resumed = resumed
        self.particles = Particles()
        self.overlay = None
        self.confirm: ConfirmDialog | None = None
        self.buttons = [
            Button((PANEL.x + 18, PANEL.bottom - 142, 140, 50), "Súgó", theme.BTN_ORANGE, icon="icons/question.png",
                   size=22, action=self.open_help),
            Button((PANEL.right - 158, PANEL.bottom - 142, 140, 50), "Menü", theme.BTN_GREY, icon="icons/home.png",
                   size=22, action=self.ask_menu),
        ]
        self.audio_buttons([(PANEL.x + 46, PANEL.bottom - 46), (PANEL.x + 106, PANEL.bottom - 46)], 48)
        self.on_new_level(intro=game.level == 1 and not resumed, resumed=resumed)

    # ------------------------------------------------------------ state
    @property
    def typing(self) -> bool:                           # M / S are letters of the word while typing
        return self.game.can_type() and self.overlay is None and self.confirm is None

    def on_new_level(self, intro=False, resumed=False):
        g = self.game
        self.disp = [float(g.player[0]), float(g.player[1])]
        self.cam = self.cam_target()
        self.facing = 1
        self.held: str | None = None
        self.held_t = 0.0
        self.flying: list[list] = []                # [token, (sx, sy), slot index, t]
        self.shake = 0.0
        self.door_anim = 0.0
        self.locked_note = False
        self.level_t = 0.0
        self.finish_t = 0.0
        if resumed and g.mode == "open" and g.player == g.maze.door:
            self.finish_t = 1.2
        if resumed:
            self.say(MSG["resumed"].format(l=g.level, k=len(g.collected), n=g.stones_total), dur=6)
        else:
            self.say(MSG["intro"] if intro else MSG["level"].format(l=g.level, n=g.stones_total), dur=6)
        self.app.store.reached(g.difficulty, g.level)
        self.persist()

    def persist(self):
        """Save the game so that Folytatás resumes it exactly (maze, Tux, stones, door, tips...)."""
        g, store = self.game, self.app.store
        if g.mode == "won":
            return
        if g.mode == "done":                       # level finished: resume at the start of the next one
            if g.level >= LEVELS:
                return
            store.saved = {"level": g.level + 1, "difficulty": g.difficulty,
                           "carry": {"used_words": sorted(g.used_words), "total_steps": g.total_steps,
                                     "total_wrong": g.total_wrong}}
        else:
            store.saved = {"level": g.level, "difficulty": g.difficulty, "game": g.to_dict()}
        store.save()

    def say(self, msg: str, color=theme.TEXT, dur=4.0):
        self.msg, self.msg_color, self.msg_t = msg, color, dur

    def sfx(self, name, vol=1.0):
        self.app.audio.play(name, vol)

    def open_help(self):
        self.held = None
        self.app.goto(HelpScene(self.app, self))

    def ask_menu(self):
        self.held = None
        self.confirm = ConfirmDialog("Vissza a menübe?", [
            "A játékot elmentem: a menüben a Folytatás gombbal pontosan innen játszhatsz tovább."],
            self.to_menu, self.cancel_confirm, yes="Menü")

    def cancel_confirm(self):
        self.confirm = None

    def to_menu(self):
        self.confirm = None
        self.persist()
        self.app.goto(MenuScene(self.app))

    # ------------------------------------------------------------ geometry
    def maze_px(self):
        m = self.game.maze
        return m.width * T, m.height * T

    def cam_target(self):
        """Top-left of the visible part of the maze (in maze pixels)."""
        mw, mh = self.maze_px()
        px, py = self.disp[0] * T + T / 2, self.disp[1] * T + T / 2
        out = []
        for p, size, view in ((px, mw, VIEW.w), (py, mh, VIEW.h)):
            if size <= view:
                out.append(-(view - size) / 2)
            else:
                out.append(max(0.0, min(size - view, p - view / 2)))
        return out

    def cell_screen(self, x, y):
        return (VIEW.x + x * T - self.cam[0], VIEW.y + y * T - self.cam[1])

    def slot_rect(self, i, n=None):
        n = n or self.game.stones_total
        size = 72 if n <= 10 else 60
        gap = 12
        total = n * size + (n - 1) * gap
        x0 = BAR.centerx - total // 2
        return pygame.Rect(x0 + i * (size + gap), BAR.y + 44, size, size)

    # ------------------------------------------------------------ actions
    def moving(self) -> bool:
        g = self.game
        return abs(self.disp[0] - g.player[0]) > 0.02 or abs(self.disp[1] - g.player[1]) > 0.02

    def step(self, direction: str):
        g = self.game
        events = g.move(direction)
        if not events or events == ["blocked"]:
            return events
        if direction in ("left", "right"):
            self.facing = -1 if direction == "left" else 1
        self.sfx("step", 0.35)
        if "stone" in events:
            tok = g.collected[-1]
            sx, sy = self.cell_screen(*g.player)
            self.flying.append([tok, (sx + T / 2, sy + T / 2), len(g.collected) - 1, 0.0])
            self.sfx("reveal")
            if g.easy:
                self.say(MSG["stone_easy"].format(x=LATIN[tok], k=len(g.collected), n=g.stones_total))
            else:
                self.say(MSG["stone"].format(k=len(g.collected), n=g.stones_total))
        if "unlocked" in events:
            self.sfx("hint")
            self.door_anim = 1.0
            self.say(MSG["unlocked"], theme.GOOD, 7)
            dx, dy = self.cell_screen(*g.maze.door)
            self.particles.sparkle(dx + T / 2, dy + T / 2, 20)
        elif "door_zone" in events:
            self.sfx("flag", 0.6)
            self.say(MSG["door_zone"], theme.TEXT, 8)
        elif "left_zone" in events:
            self.say(MSG["left_zone"], theme.TEXT_SOFT, 4)
        if g.mode == "collect" and g.player == g.maze.door and not self.locked_note:
            self.locked_note = True
            self.say(MSG["locked_walk"], theme.TEXT_SOFT, 4)
        if "stone" in events and "level_done" not in events:
            self.persist()
        if "level_done" in events:
            self.held = None
            self.sfx("level")
            self.overlay = LevelOverlay(self.app, self)
        return events

    def submit(self):
        g = self.game
        res = g.submit()
        if res == "correct":
            self.sfx("hint_gain")
            self.say(MSG["correct"], theme.GOOD, 8)
            dx, dy = self.cell_screen(*g.maze.door)
            self.particles.confetti(dx + T / 2, dy + T / 2, 90, 360)
            if g.player == g.maze.door:        # standing on the door: walk through it in a moment
                self.finish_t = 1.2
        elif res == "wrong":
            self.sfx("denied")
            self.shake = 0.45
            msg = MSG["wrong"]
            if g.wrong >= 3 and g.easy:
                msg += " " + MSG["wrong_first"].format(x=g.word[0])
            elif g.wrong >= 2 and g.has_long_consonant():
                msg += " " + MSG["wrong_long"]
            self.say(msg, theme.WRONG, 7)
        elif res == "empty":
            self.say(MSG["empty"], theme.TEXT_SOFT, 3)
        if res in ("correct", "wrong"):
            self.persist()

    # ------------------------------------------------------------ events
    def handle(self, event):
        if self.confirm:
            return self.confirm.handle(event)
        if self.overlay:
            return self.overlay.handle(event)
        g = self.game
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.ask_menu()
                return True
            if event.key == pygame.K_F1:
                self.open_help()
                return True
            if event.key in ARROWS:
                self.held, self.held_t = ARROWS[event.key], 0.0
                if not self.moving():
                    self.step(self.held)
                else:
                    self.queued = self.held
                return True
            if g.can_type():
                if event.key == pygame.K_BACKSPACE:
                    g.backspace()
                    return True
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.submit()
                    return True
                ch = typed_char(event)
                if ch and g.type_char(ch):
                    self.sfx("click", 0.5)
                    return True
                return super().handle(event)
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) or typed_char(event):
                if g.mode == "collect" and typed_char(event) not in ("m", "s"):
                    self.say(MSG["need_door"], theme.TEXT_SOFT, 3)
                elif g.mode == "guess":
                    self.say(MSG["need_near"], theme.TEXT_SOFT, 3)
                return True
        if event.type == pygame.KEYUP and event.key in ARROWS and ARROWS[event.key] == self.held:
            self.held = None
            return True
        return super().handle(event)

    # ------------------------------------------------------------ update
    def update(self, dt):
        super().update(dt)
        g = self.game
        self.level_t += dt
        if self.overlay:
            self.overlay.update(dt)
        if self.confirm:
            self.confirm.update(dt)
        # smooth walking
        for i in (0, 1):
            d = g.player[i] - self.disp[i]
            stepv = dt / MOVE_TIME
            self.disp[i] = g.player[i] if abs(d) <= stepv else self.disp[i] + math.copysign(stepv, d)
        queued = getattr(self, "queued", None)
        if queued and not self.moving() and not self.overlay:
            self.queued = None
            self.step(queued)
        if self.held and not self.overlay and not self.confirm:
            self.held_t += dt
            if self.held_t >= REPEAT_DELAY and not self.moving():
                pressed = pygame.key.get_pressed() if pygame.display.get_init() else None
                if pressed is not None and not any(pressed[k] for k, d in ARROWS.items() if d == self.held) \
                        and not self.app.headless:
                    self.held = None
                else:
                    self.step(self.held)
        tgt = self.cam_target()
        k = min(1.0, dt * 10)
        self.cam = [self.cam[0] + (tgt[0] - self.cam[0]) * k, self.cam[1] + (tgt[1] - self.cam[1]) * k]
        for f in self.flying:
            f[3] += dt / 0.45
        self.flying = [f for f in self.flying if f[3] < 1.0]
        if self.finish_t > 0:
            self.finish_t -= dt
            if self.finish_t <= 0 and not self.overlay and g.enter_door():
                self.held = None
                self.sfx("level")
                self.overlay = LevelOverlay(self.app, self)
        self.shake = max(0.0, self.shake - dt)
        self.door_anim = max(0.0, self.door_anim - dt)
        self.msg_t -= dt
        self.particles.update(dt)

    # ------------------------------------------------------------ draw
    def draw(self, surf):
        self.draw_maze(surf)
        self.draw_bar(surf)
        self.draw_panel(surf)
        super().draw(surf)
        self.particles.draw(surf)
        if self.overlay:
            self.overlay.draw(surf)
        if self.confirm:
            self.confirm.draw(surf)

    def draw_maze(self, surf):
        g, m = self.game, self.game.maze
        card(surf, VIEW.inflate(16, 16), color=(236, 230, 252), radius=24)
        clip = surf.get_clip()
        surf.set_clip(VIEW)
        surf.fill(theme.VOID, VIEW)
        x0, y0 = int(self.cam[0] // T) - 1, int(self.cam[1] // T) - 1
        nx, ny = VIEW.w // T + 3, VIEW.h // T + 3
        floor, wall = image("tiles/floor.png", T), image("tiles/wall.png", T)
        for cy in range(max(0, y0), min(m.height, y0 + ny)):
            for cx in range(max(0, x0), min(m.width, x0 + nx)):
                sx, sy = self.cell_screen(cx, cy)
                v = m.grid[cy][cx]
                if v == WALL:
                    surf.blit(wall, (sx, sy))
                    continue
                surf.blit(floor, (sx, sy))
                if v == START:
                    surf.blit(image("tiles/start.png", T), (sx, sy))
                elif v == DOOR:
                    self.draw_door(surf, sx, sy)
        for (cx, cy), tok in g.stones.items():
            sx, sy = self.cell_screen(cx, cy)
            if -T < sx - VIEW.x < VIEW.w + T and -T < sy - VIEW.y < VIEW.h + T:
                bob = math.sin(self.t * 3 + cx * 1.3 + cy) * 2.5
                pygame.draw.ellipse(surf, (225, 208, 186), (sx + 12, sy + T - 14, T - 24, 9))
                surf.blit(art.stone(tok, 54), (sx + 5, sy + 3 + bob))
        # Tux
        sx, sy = VIEW.x + self.disp[0] * T - self.cam[0], VIEW.y + self.disp[1] * T - self.cam[1]
        walking = self.moving()
        hop = abs(math.sin(self.t * 18)) * 4 if walking else math.sin(self.t * 2.5) * 1.5
        mood = "wizard_happy" if g.mode == "open" else "wizard"
        tux = image(f"penguins/{mood}.png", 76)
        if self.facing < 0:
            tux = pygame.transform.flip(tux, True, False)
        surf.blit(tux, (sx + (T - 76) // 2, sy + T - 76 - hop))
        surf.set_clip(clip)

    def draw_door(self, surf, sx, sy):
        g = self.game
        if g.mode in ("open", "done"):
            name = "door_open"
        elif g.mode == "guess":
            name = "door_unlocked"
            pulse = 0.5 + 0.5 * math.sin(self.t * 4)
            ring = pygame.Surface((T + 24, T + 24), pygame.SRCALPHA)
            pygame.draw.circle(ring, (126, 232, 166, int(70 + 80 * pulse)), (T // 2 + 12, T // 2 + 12),
                               T // 2 + 8 + int(4 * pulse), 5)
            surf.blit(ring, (sx - 12, sy - 12))
        else:
            name = "door_locked"
        surf.blit(image(f"tiles/{name}.png", T), (sx, sy))
        if self.door_anim > 0 and g.mode == "guess":     # the padlock falls off
            t = 1 - self.door_anim
            lock = image("tiles/door_locked.png", T).subsurface((14, 22, 36, 36))
            lock = lock.copy()
            lock.set_alpha(int(255 * (1 - t)))
            surf.blit(lock, (sx + 14 + t * 10, sy + 22 + t * t * 60))

    def draw_bar(self, surf):
        g = self.game
        card(surf, BAR, radius=24)
        title = "Kőtartó"
        if g.mode == "guess":
            title += " – rakd ki belőlük a szót!"
        text(surf, title, 24, theme.TEXT, "black", midleft=(BAR.x + 22, BAR.y + 22))
        text(surf, f"{len(g.collected)} / {g.stones_total}", 24, theme.TEXT_SOFT, "black",
             midright=(BAR.right - 22, BAR.y + 22))
        flying = {f[2] for f in self.flying}
        for i in range(g.stones_total):
            r = self.slot_rect(i)
            if i < len(g.collected) and i not in flying:
                tok = g.collected[i]
                surf.blit(art.stone(tok, r.w), r)
                if g.easy:
                    art.latin_label(surf, tok, (r.centerx, r.bottom + 14), 20)
            else:
                back = art.stone(None, r.w).copy()
                back.set_alpha(150)
                surf.blit(back, r)
        for tok, (fx, fy), idx, t in self.flying:
            r = self.slot_rect(idx)
            e = ease_out(t)
            x = fx + (r.centerx - fx) * e
            y = fy + (r.centery - fy) * e - math.sin(e * math.pi) * 60
            size = int(50 + (r.w - 50) * e)
            img = art.stone(tok, size)
            surf.blit(img, img.get_rect(center=(x, y)))

    def draw_panel(self, surf):
        g = self.game
        card(surf, PANEL, radius=26)
        rainbow_title(surf, "TuxoRovás", 46, (PANEL.centerx, PANEL.y + 40), self.t, wave=2)
        y = PANEL.y + 84
        chip = pygame.Rect(PANEL.x + 18, y, 140, 40)
        pygame.draw.rect(surf, (236, 228, 252), chip, border_radius=20)
        text(surf, f"{g.level}. szint / {LEVELS}", 22, theme.TEXT, "black", center=chip.center)
        chip2 = pygame.Rect(PANEL.right - 158, y, 140, 40)
        col = theme.BTN_BLUE[0] if g.easy else theme.BTN_PURPLE[0]
        pygame.draw.rect(surf, col, chip2, border_radius=20)
        text(surf, DIFF_NAME[g.difficulty], 22, theme.WHITE, "black", center=chip2.center)
        y += 56
        # status
        if g.mode == "collect":
            status, scol = f"Kövek: {len(g.collected)} / {g.stones_total}", theme.TEXT
        elif g.mode == "guess":
            status, scol = "A lakat lehullott!", theme.GOOD
        else:
            status, scol = "Nyitva az ajtó!", theme.GOOD
        text(surf, status, 24, scol, "black", center=(PANEL.centerx, y + 12))
        y += 40
        # the guess box
        active = g.can_type()
        text(surf, "Tipp:", 22, theme.TEXT, "black", midleft=(PANEL.x + 22, y + 12))
        y += 28
        box = pygame.Rect(PANEL.x + 18, y, PANEL.w - 36, 62)
        if self.shake > 0:
            box.x += int(math.sin(self.shake * 60) * 8 * self.shake / 0.45)
        pygame.draw.rect(surf, theme.WHITE if active else (244, 240, 250), box, border_radius=16)
        border = theme.WRONG if self.shake > 0 else (theme.BTN_MINT[1] if active else theme.CARD_BORDER)
        pygame.draw.rect(surf, border, box, 4, border_radius=16)
        shown = g.guess
        tw = 0
        if shown:
            size = 34 if font(34, "black").size(shown)[0] < box.w - 30 else 26
            r = text(surf, shown, size, theme.TEXT, "black", midleft=(box.x + 14, box.centery + 3))
            tw = r.w
        elif not active:
            hint = "az ajtónál írhatsz" if g.mode == "guess" else ("–" if g.mode == "collect" else "kitaláltad!")
            text(surf, hint, 20, theme.TEXT_SOFT, "bold", midleft=(box.x + 14, box.centery + 2))
        if active and int(self.t * 2) % 2 == 0:
            cx = box.x + 16 + tw
            pygame.draw.line(surf, theme.TEXT, (cx, box.y + 14), (cx, box.bottom - 14), 3)
        y += 72
        if active:
            text(surf, "Enter: küldés  ·  Backspace: törlés", 17, theme.TEXT_SOFT, "bold",
                 center=(PANEL.centerx, y))
        y += 22
        # message
        f = font(21, "bold")
        lines = wrap(self.msg, f, PANEL.w - 44)
        col = self.msg_color if self.msg_t > 0 else theme.TEXT_SOFT      # older messages fade to grey
        for i, line in enumerate(lines[:7]):
            text(surf, line, 21, col, "bold", center=(PANEL.centerx, y + 16 + i * 27))
        # little penguin
        tux = image("penguins/wizard_happy.png" if g.mode in ("open", "done") else "penguins/wizard.png", 74)
        surf.blit(tux, tux.get_rect(bottomright=(PANEL.right - 14, PANEL.bottom - 10)))


# ===================================================================== overlays
class LevelOverlay:
    """Level solved: the word in rovás (right to left) with its Latin letters."""

    def __init__(self, app, play: PlayScene):
        self.app, self.play = app, play
        self.t = 0.0
        g = play.game
        self.last = g.level >= LEVELS
        label = "Győzelem!" if self.last else "Tovább a következő szintre"
        self.btn = Button((W // 2 - 200, 520, 400, 60), label, theme.BTN_MINT,
                          icon="icons/trophy.png" if self.last else "icons/arrow_right.png", size=26,
                          action=self.next)
        play.persist()
        play.particles.confetti(W // 2, 250, 120, 480)

    def next(self):
        g = self.play.game
        if g.next_level():
            self.play.overlay = None
            self.play.on_new_level()
        else:
            self.app.store.saved = None
            self.app.store.stats["won"] += 1
            self.app.store.save()
            self.app.audio.play("victory")
            self.app.audio.duck(4)
            self.play.overlay = VictoryOverlay(self.app, self.play)

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            if self.t > 0.3:
                self.next()
            return True
        self.btn.handle(event)
        return True

    def update(self, dt):
        self.t += dt
        self.btn.update(dt)

    def draw(self, surf):
        g = self.play.game
        veil(surf, 130)
        box = pygame.Rect(W // 2 - 420, 110, 840, 500)
        card(surf, box, radius=32)
        rainbow_title(surf, f"{g.level}. szint kész!", 58, (W // 2, 168), self.t, wave=3)
        text(surf, g.word, 52, theme.TEXT, "black", center=(W // 2, 248))
        toks = g.solution_tokens()
        size = 70 if len(toks) <= 8 else 60
        stone_row(surf, toks, (W // 2, 350), size, 10, latin=True, rtl=True, label_size=20)
        text(surf, "Rovással, jobbról balra írva", 20, theme.TEXT_SOFT, "bold", center=(W // 2, 440))
        text(surf, f"Lépések: {g.steps}   ·   Rossz tippek: {g.wrong}", 22, theme.TEXT, "bold",
             center=(W // 2, 478))
        self.btn.draw(surf)


class VictoryOverlay:
    def __init__(self, app, play: PlayScene):
        self.app, self.play = app, play
        self.t = 0.0
        self.buttons = [Button((W // 2 - 260, 560, 240, 60), "Új játék", theme.BTN_ORANGE, icon="icons/restart.png",
                               size=26, action=lambda: app.new_game()),
                        Button((W // 2 + 20, 560, 240, 60), "Menü", theme.BTN_MINT, icon="icons/home.png", size=26,
                               action=lambda: app.goto(MenuScene(app)))]
        self.nav = MenuNav(self.buttons, default=1)
        self.rain = 0.0

    def handle(self, event):
        if self.nav.handle(event):
            return True
        for b in self.buttons:
            if b.handle(event):
                return True
        return True

    def update(self, dt):
        self.t += dt
        self.rain += dt
        while self.rain > 0.05:
            self.rain -= 0.05
            import random
            self.play.particles.rain(random.uniform(0, W))
        for b in self.buttons:
            b.update(dt)

    def draw(self, surf):
        g = self.play.game
        veil(surf, 130)
        box = pygame.Rect(W // 2 - 420, 70, 840, 580)
        card(surf, box, radius=32)
        rainbow_title(surf, "Kijutottál a labirintusból!", 54, (W // 2, 128), self.t, wave=3)
        img = image("penguins/wizard_crown.png", 220)
        surf.blit(img, img.get_rect(center=(W // 2, 300 + math.sin(self.t * 2) * 6)))
        text(surf, "Gratulálok! Mind a nyolc szint ajtaját kinyitottad.", 26, theme.TEXT, "bold",
             center=(W // 2, 440))
        text(surf, f"Nehézség: {DIFF_NAME[g.difficulty]}   ·   Lépések: {g.total_steps}   ·   "
                   f"Rossz tippek: {g.total_wrong}", 22, theme.TEXT_SOFT, "bold", center=(W // 2, 484))
        for b in self.buttons:
            b.draw(surf)
        self.nav.draw(surf, self.t)


# ===================================================================== help
class HelpScene(Scene):
    music = None
    TOP, BOTTOM = 92, H - 84
    HINT_H = 26                       # strip at the bottom of the card for the scroll hint (no overlap)

    def __init__(self, app, back: Scene | None = None):
        super().__init__(app)
        self.back = back
        self.buttons = [Button((W // 2 - 120, H - 70, 240, 54), "Rendben", theme.BTN_MINT, action=self.leave)]
        self.content = self.build_content(W - 120)
        self.scroll = 0.0
        self.target = 0.0

    def leave(self):
        self.app.goto(self.back or MenuScene(self.app))

    @property
    def max_scroll(self):
        return max(0, self.content.get_height() - (self.BOTTOM - self.TOP - self.HINT_H))

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_F1):
                self.leave()
                return True
            step = {pygame.K_DOWN: 60, pygame.K_UP: -60, pygame.K_PAGEDOWN: 400, pygame.K_PAGEUP: -400,
                    pygame.K_SPACE: 400, pygame.K_HOME: -10 ** 6, pygame.K_END: 10 ** 6}.get(event.key)
            if step:
                self.target = max(0, min(self.max_scroll, self.target + step))
                return True
        if event.type == pygame.MOUSEWHEEL:
            self.target = max(0, min(self.max_scroll, self.target - event.y * 70))
            return True
        return super().handle(event)

    def update(self, dt):
        super().update(dt)
        self.scroll += (self.target - self.scroll) * min(1.0, dt * 12)

    @staticmethod
    def build_content(width: int) -> pygame.Surface:
        surf = pygame.Surface((width, 3400), pygame.SRCALPHA)
        y = 10
        f = font(20, "medium")
        colors = theme.TITLE_COLORS

        def heading(msg, i):
            nonlocal y
            col = colors[i % len(colors)]
            pygame.draw.circle(surf, col, (14, y + 16), 11)
            text(surf, msg, 28, col, "black", midleft=(34, y + 16))
            y += 42

        def para(msg, x=34, w=None):
            nonlocal y
            for line in wrap(msg, f, (w or width - 60)):
                text(surf, line, 20, theme.TEXT, "medium", topleft=(x, y))
                y += 27
            y += 6

        for i, (head, paras) in enumerate(HELP_SECTIONS):
            heading(head, i)
            for p in paras:
                para(p)
            y += 8
        # the rovás chart, made of the game's own stones
        heading(CHART_TITLE, 5)
        cols, size, cw, ch = 13, 64, (width - 40) // 13, 112
        for i, tok in enumerate(TOKENS):
            cx = 20 + (i % cols) * cw + cw // 2
            cy = y + (i // cols) * ch
            surf.blit(art.stone(tok, size), (cx - size // 2, cy))
            art.latin_label(surf, tok, (cx, cy + size + 18), 20)
        y += ((len(TOKENS) + cols - 1) // cols) * ch + 10
        heading(LOOK_TITLE, 6)
        x = 34
        for a, b in LOOKALIKES[:6]:
            for tok in (a, b):
                surf.blit(art.stone(tok, 64), (x, y))
                art.latin_label(surf, tok, (x + 32, y + 82), 20)
                x += 70
            x += 34
        y += 112
        para(LOOK_TEXT)
        y += 8
        # the Tatárlaka disc (kept from the original game)
        heading(KORONG_TITLE, 0)
        kor = image("images/korong.png")
        kor = pygame.transform.smoothscale(kor, (220, 220))
        pygame.draw.circle(surf, (255, 248, 236), (34 + 120, y + 120), 122)
        surf.blit(kor, (44, y + 10))
        ty = y
        y = ty + 4
        for p in KORONG_TEXT:
            for line in wrap(p, f, width - 340):
                text(surf, line, 20, theme.TEXT, "medium", topleft=(300, y))
                y += 27
            y += 10
        y = max(y, ty + 250) + 10
        for line in wrap(CREDIT, font(17, "bold"), width - 60):
            text(surf, line, 17, theme.TEXT_SOFT, "bold", topleft=(34, y))
            y += 24
        return surf.subsurface((0, 0, width, y + 10)).copy()

    def draw(self, surf):
        rainbow_title(surf, "Súgó", 58, (W // 2, 46), self.t, wave=3)
        box = pygame.Rect(30, self.TOP - 12, W - 60, self.BOTTOM - self.TOP + 24)
        card(surf, box, radius=28)
        clip = surf.get_clip()
        view = box.inflate(-8, -8)
        view.h -= self.HINT_H
        surf.set_clip(view)
        surf.blit(self.content, (60, self.TOP - int(self.scroll)))
        surf.set_clip(clip)
        if self.max_scroll > 0:                         # scroll bar
            track = pygame.Rect(box.right - 18, box.y + 20, 8, box.h - 40)
            pygame.draw.rect(surf, (236, 228, 252), track, border_radius=4)
            vis = (self.BOTTOM - self.TOP - self.HINT_H) / self.content.get_height()
            th = max(40, int(track.h * vis))
            ty = track.y + int((track.h - th) * (self.scroll / self.max_scroll))
            pygame.draw.rect(surf, theme.BTN_PURPLE[0], (track.x, ty, 8, th), border_radius=4)
            pygame.draw.line(surf, (236, 228, 252), (box.x + 24, view.bottom), (box.right - 30, view.bottom), 2)
            hint = "▼ görgess (nyilak / egérgörgő)" if self.scroll < self.max_scroll - 4 else "▲ a súgó vége"
            text(surf, hint, 16, theme.TEXT_SOFT, "bold", midright=(box.right - 30, view.bottom + self.HINT_H // 2))
        super().draw(surf)


# ===================================================================== app
class App:
    def __init__(self, headless: bool = False, fullscreen: bool | None = None, audio: bool = True,
                 store: Store | None = None, words_file=None):
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        self.headless = headless or os.environ.get("SDL_VIDEODRIVER") == "dummy"
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_caption("TuxoRovás")
        try:
            pygame.display.set_icon(pygame.image.load(str(icon_path())))
        except pygame.error:
            pass
        self.store = store or Store()
        self.words = load_words(words_file or words_path())
        self.audio = Audio(self.store.settings, enable=audio)
        Button.on_hover = lambda: self.audio.play("hover", 0.6)
        Button.on_click = lambda: self.audio.play("click")
        fs = self.store.settings.get("fullscreen", False) if fullscreen is None else fullscreen
        self.screen = self._set_mode(fs)
        self.clock = pygame.time.Clock()
        self.snow = Snow(16)
        self.scene: Scene = MenuScene(self)
        self.audio.play_music(self.scene.music)
        self.running = True

    def _set_mode(self, fullscreen: bool):
        flags = pygame.SCALED | (pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE)
        if self.headless:
            flags = 0
        try:
            screen = pygame.display.set_mode((W, H), flags)
        except pygame.error:
            screen = pygame.display.set_mode((W, H))
        # IBus & co. would otherwise swallow letter keys (key == 0) - see keyinput.py
        disable_text_input()
        return screen

    def goto(self, scene: Scene):
        disable_text_input()
        self.scene = scene
        if scene.music:
            self.audio.play_music(scene.music)

    def new_game(self, difficulty: str | None = None, level: int = 1, seed: int | None = None,
                 carry: dict | None = None):
        diff = difficulty or self.store.settings.get("difficulty", "easy")
        if carry is None:
            self.store.stats["played"] += 1
        game = Game(diff, self.words, level=level, seed=seed)
        if carry:
            try:
                game.used_words |= set(map(str, carry.get("used_words", [])))
                game.total_steps = int(carry.get("total_steps", 0))
                game.total_wrong = int(carry.get("total_wrong", 0))
            except (TypeError, ValueError):
                pass
        self.goto(PlayScene(self, game))

    def continue_game(self):
        """Folytatás: restore the saved game exactly; an old/broken save restarts its level."""
        s = self.store.saved
        if not s:
            return
        if s.get("game"):
            try:
                game = Game.from_dict(s["game"], words=self.words)
            except (KeyError, TypeError, ValueError, IndexError):
                game = None
            if game is not None:
                self.goto(PlayScene(self, game, resumed=True))
                return
        self.new_game(s["difficulty"], s["level"], carry=s.get("carry") or {})

    def toggle_music(self):
        self.audio.toggle_music()
        self.store.save()

    def toggle_sfx(self):
        self.audio.toggle_sfx()
        self.store.save()

    def toggle_fullscreen(self):
        s = self.store.settings
        s["fullscreen"] = not s.get("fullscreen", False)
        self.store.save()
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            self.screen = self._set_mode(s["fullscreen"])
        disable_text_input()

    def quit(self):
        self.running = False

    def step(self, dt: float, events=()):
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
                continue
            if event.type == pygame.KEYDOWN and not self.scene.typing:
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                    continue
                ch = letter(event)
                if ch == "m" and not event.mod & pygame.KMOD_CTRL:
                    self.toggle_music()
                    continue
                if ch == "s" and not event.mod & pygame.KMOD_CTRL:
                    self.toggle_sfx()
                    continue
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
                continue
            self.scene.handle(event)
        self.audio.update(dt)
        self.snow.update(dt)
        self.scene.update(dt)
        draw_background(self.screen, self.snow)
        self.scene.draw(self.screen)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(theme.FPS) / 1000.0, 0.1)
            self.step(dt, pygame.event.get())
            pygame.display.flip()
        if isinstance(self.scene, PlayScene):
            self.scene.persist()
        self.store.save()
        self.audio.shutdown()
        pygame.quit()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tuxorovas", description="TuxoRovás – pingvines labirintus rovásjelekkel")
    parser.add_argument("--fullscreen", action="store_true", help="teljes képernyő")
    parser.add_argument("--mute", action="store_true", help="hang nélkül (nem nyitja meg a hangeszközt)")
    parser.add_argument("--version", action="version", version=f"TuxoRovás {__version__}")
    args = parser.parse_args(argv)
    app = App(fullscreen=True if args.fullscreen else None, audio=not args.mute)
    app.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
