"""
Shape Sequence Memory Game
==========================
A beginner-friendly Pygame memory game where the player watches
a flashing shape sequence and repeats it by clicking the buttons.

How to run:
    pip install pygame
    python main.py
"""

import pygame
import sys
import json
import os
import random
import math

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
WINDOW_WIDTH  = 900
WINDOW_HEIGHT = 700
FPS           = 60
TITLE         = "Shape Sequence Memory Game"

BEST_SCORE_FILE = "best_score.json"

# Colours (R, G, B)
BG_TOP        = (10,  20,  60)
BG_BOTTOM     = (20,  50, 100)
WHITE         = (255, 255, 255)
BLACK         = (0,   0,   0)
DARK_PANEL    = (15,  30,  70)
PANEL_BORDER  = (60,  90, 160)
TEXT_LIGHT    = (200, 220, 255)
TEXT_DIM      = (120, 150, 200)

# Shape button normal colours
RED_NORMAL    = (180,  40,  40)
BLUE_NORMAL   = ( 40,  80, 180)
GREEN_NORMAL  = ( 40, 160,  60)
YELLOW_NORMAL = (200, 170,  20)

# Shape button highlight colours (when flashing)
RED_FLASH     = (255,  90,  90)
BLUE_FLASH    = ( 90, 160, 255)
GREEN_FLASH   = (100, 255, 120)
YELLOW_FLASH  = (255, 240,  80)

# Outline colours (slightly brighter than normal)
RED_OUTLINE    = (255, 120, 120)
BLUE_OUTLINE   = (120, 180, 255)
GREEN_OUTLINE  = (120, 220, 140)
YELLOW_OUTLINE = (255, 230, 100)

# UI control button colours
BTN_START  = ( 40, 160,  80)
BTN_REPLAY = ( 40, 120, 200)
BTN_RESET  = (180, 100,  20)
BTN_QUIT   = (160,  40,  40)
BTN_HOVER  = (255, 255, 255)

# Game states
STATE_IDLE      = "idle"
STATE_FLASHING  = "flashing"
STATE_INPUT     = "input"
STATE_SUCCESS   = "success"
STATE_GAMEOVER  = "gameover"

# Shape identifiers
SHAPE_CIRCLE   = 0
SHAPE_SQUARE   = 1
SHAPE_TRIANGLE = 2
SHAPE_DIAMOND  = 3

SHAPE_NAMES = ["Circle", "Square", "Triangle", "Diamond"]

# Flash timing (milliseconds)
FLASH_ON_MS   = 600   # how long a shape stays bright
FLASH_OFF_MS  = 300   # gap between flashes
PRE_DELAY_MS  = 800   # pause before the sequence begins
SUCCESS_MS    = 1200  # how long the success message shows
GAMEOVER_MS   = 2000  # how long the game-over screen shows

# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def load_best_score() -> int:
    """Load the best score from the JSON file.  Returns 0 if the file is
    missing or unreadable."""
    if not os.path.exists(BEST_SCORE_FILE):
        return 0
    try:
        with open(BEST_SCORE_FILE, "r") as f:
            data = json.load(f)
            return int(data.get("best_score", 0))
    except (json.JSONDecodeError, ValueError, KeyError):
        return 0


def save_best_score(score: int) -> None:
    """Persist the best score to a JSON file next to the script."""
    with open(BEST_SCORE_FILE, "w") as f:
        json.dump({"best_score": score}, f)


def draw_gradient_background(surface: pygame.Surface) -> None:
    """Draw a vertical gradient from BG_TOP to BG_BOTTOM."""
    for y in range(WINDOW_HEIGHT):
        t = y / WINDOW_HEIGHT
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WINDOW_WIDTH, y))


# ---------------------------------------------------------------------------
# Shape drawing helpers
# ---------------------------------------------------------------------------

def draw_circle_shape(surface, cx, cy, radius, fill_colour, outline_colour,
                      alpha=255):
    """Draw a filled circle with an outline onto *surface*."""
    # Use a temporary surface so we can apply per-shape alpha.
    size = radius * 2 + 8
    tmp = pygame.Surface((size, size), pygame.SRCALPHA)
    c = (size // 2, size // 2)
    # Shadow
    pygame.draw.circle(tmp, (0, 0, 0, 80), (c[0] + 4, c[1] + 4), radius)
    # Fill
    fc = (*fill_colour, alpha)
    pygame.draw.circle(tmp, fc, c, radius)
    # Outline
    oc = (*outline_colour, min(255, alpha + 40))
    pygame.draw.circle(tmp, oc, c, radius, 4)
    surface.blit(tmp, (cx - size // 2, cy - size // 2))


def draw_square_shape(surface, cx, cy, half, fill_colour, outline_colour,
                      alpha=255):
    """Draw a filled square with an outline."""
    size = half * 2 + 8
    tmp = pygame.Surface((size, size), pygame.SRCALPHA)
    off = 4
    rect = pygame.Rect(off, off, half * 2, half * 2)
    # Shadow
    shadow_rect = rect.move(4, 4)
    pygame.draw.rect(tmp, (0, 0, 0, 80), shadow_rect, border_radius=10)
    # Fill
    pygame.draw.rect(tmp, (*fill_colour, alpha), rect, border_radius=10)
    # Outline
    pygame.draw.rect(tmp, (*outline_colour, min(255, alpha + 40)), rect,
                     width=4, border_radius=10)
    surface.blit(tmp, (cx - size // 2, cy - size // 2))


def draw_triangle_shape(surface, cx, cy, size, fill_colour, outline_colour,
                        alpha=255):
    """Draw a filled equilateral triangle with an outline."""
    h = int(size * math.sqrt(3) / 2)
    pts = [
        (cx,          cy - h * 2 // 3),
        (cx - size,   cy + h // 3),
        (cx + size,   cy + h // 3),
    ]
    tmp_w = size * 2 + 20
    tmp_h = h + 20
    tmp = pygame.Surface((tmp_w, tmp_h), pygame.SRCALPHA)
    offset_x = size + 10
    offset_y = 10
    local_pts = [(p[0] - cx + offset_x, p[1] - cy + offset_y + h * 2 // 3)
                 for p in pts]
    shadow_pts = [(p[0] + 4, p[1] + 4) for p in local_pts]
    pygame.draw.polygon(tmp, (0, 0, 0, 80), shadow_pts)
    pygame.draw.polygon(tmp, (*fill_colour, alpha), local_pts)
    pygame.draw.polygon(tmp, (*outline_colour, min(255, alpha + 40)),
                        local_pts, 4)
    surface.blit(tmp, (cx - offset_x, cy - offset_y - h * 2 // 3))


def draw_diamond_shape(surface, cx, cy, half, fill_colour, outline_colour,
                       alpha=255):
    """Draw a filled diamond (rotated square) with an outline."""
    pts = [
        (cx,          cy - half),
        (cx + half,   cy),
        (cx,          cy + half),
        (cx - half,   cy),
    ]
    tmp_w = half * 2 + 20
    tmp_h = half * 2 + 20
    tmp = pygame.Surface((tmp_w, tmp_h), pygame.SRCALPHA)
    off = 10
    local_pts = [(p[0] - cx + off, p[1] - cy + off) for p in pts]
    shadow_pts = [(p[0] + 4, p[1] + 4) for p in local_pts]
    pygame.draw.polygon(tmp, (0, 0, 0, 80), shadow_pts)
    pygame.draw.polygon(tmp, (*fill_colour, alpha), local_pts)
    pygame.draw.polygon(tmp, (*outline_colour, min(255, alpha + 40)),
                        local_pts, 4)
    surface.blit(tmp, (cx - off, cy - off))


# ---------------------------------------------------------------------------
# UI button helper
# ---------------------------------------------------------------------------

class UIButton:
    """A simple rectangular button with hover highlight."""

    def __init__(self, rect: pygame.Rect, label: str, colour, font):
        self.rect   = rect
        self.label  = label
        self.colour = colour
        self.font   = font

    def draw(self, surface, mouse_pos, enabled=True):
        hovered = self.rect.collidepoint(mouse_pos) and enabled
        border_col = (255, 255, 255) if hovered else (100, 140, 200)
        alpha = 255 if enabled else 140
        # Panel background
        panel = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        r, g, b = self.colour
        if hovered:
            r = min(255, r + 40)
            g = min(255, g + 40)
            b = min(255, b + 40)
        panel.fill((r, g, b, alpha))
        surface.blit(panel, self.rect.topleft)
        pygame.draw.rect(surface, border_col, self.rect, 2, border_radius=6)
        text_col = WHITE if enabled else TEXT_DIM
        txt = self.font.render(self.label, True, text_col)
        surface.blit(txt,
                     txt.get_rect(center=self.rect.center))

    def is_clicked(self, event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False


# ---------------------------------------------------------------------------
# Shape button
# ---------------------------------------------------------------------------

class ShapeButton:
    """One of the four interactive shape buttons."""

    def __init__(self, shape_id: int, cx: int, cy: int, size: int):
        self.shape_id     = shape_id
        self.cx           = cx
        self.cy           = cy
        self.size         = size          # "radius" / half-size
        self.hit_rect     = pygame.Rect(cx - size, cy - size,
                                        size * 2, size * 2)
        self.flashing     = False
        self.flash_alpha  = 255           # current brightness alpha

    # Colours by state -------------------------------------------------------
    def _colours(self):
        normals  = [RED_NORMAL,    BLUE_NORMAL,    GREEN_NORMAL,    YELLOW_NORMAL]
        flashes  = [RED_FLASH,     BLUE_FLASH,     GREEN_FLASH,     YELLOW_FLASH]
        outlines = [RED_OUTLINE,   BLUE_OUTLINE,   GREEN_OUTLINE,   YELLOW_OUTLINE]
        n = normals[self.shape_id]
        f = flashes[self.shape_id]
        o = outlines[self.shape_id]
        if self.flashing:
            # Interpolate between normal and flash colour
            t = self.flash_alpha / 255
            fill = tuple(int(n[i] + (f[i] - n[i]) * t) for i in range(3))
        else:
            fill = n
        return fill, o

    # Draw -------------------------------------------------------------------
    def draw(self, surface):
        fill, outline = self._colours()
        a = 255
        if self.shape_id == SHAPE_CIRCLE:
            draw_circle_shape(surface, self.cx, self.cy,
                              self.size, fill, outline, a)
        elif self.shape_id == SHAPE_SQUARE:
            draw_square_shape(surface, self.cx, self.cy,
                              self.size, fill, outline, a)
        elif self.shape_id == SHAPE_TRIANGLE:
            draw_triangle_shape(surface, self.cx, self.cy,
                                self.size, fill, outline, a)
        elif self.shape_id == SHAPE_DIAMOND:
            draw_diamond_shape(surface, self.cx, self.cy,
                               self.size, fill, outline, a)
        # Shape label
        # (drawn by the Game class so we can pass fonts in)

    def contains(self, pos) -> bool:
        return self.hit_rect.collidepoint(pos)


# ---------------------------------------------------------------------------
# Main Game class
# ---------------------------------------------------------------------------

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock  = pygame.time.Clock()

        # Fonts
        self.font_title  = pygame.font.SysFont("segoeui", 36, bold=True)
        self.font_large  = pygame.font.SysFont("segoeui", 28, bold=True)
        self.font_medium = pygame.font.SysFont("segoeui", 22)
        self.font_small  = pygame.font.SysFont("segoeui", 18)
        self.font_btn    = pygame.font.SysFont("segoeui", 17, bold=True)

        # Best score
        self.best_score = load_best_score()

        # Build shape buttons (2×2 grid, centred in the upper portion)
        self._build_shape_buttons()

        # Build UI control buttons (right sidebar)
        self._build_ui_buttons()

        # Game state
        self._reset_game_state()

    # -----------------------------------------------------------------------
    # Layout helpers
    # -----------------------------------------------------------------------

    def _build_shape_buttons(self):
        """Create four ShapeButton objects arranged in a 2×2 grid."""
        grid_cx = 340   # horizontal centre of the 2×2 grid
        grid_cy = 340   # vertical centre
        gap     = 140   # distance from grid centre to each button centre
        sz      = 90    # shape "radius" / half-size

        positions = [
            (grid_cx - gap, grid_cy - gap),  # top-left   → circle
            (grid_cx + gap, grid_cy - gap),  # top-right  → square
            (grid_cx - gap, grid_cy + gap),  # bottom-left  → triangle
            (grid_cx + gap, grid_cy + gap),  # bottom-right → diamond
        ]
        self.shape_buttons = [
            ShapeButton(SHAPE_CIRCLE,   *positions[0], sz),
            ShapeButton(SHAPE_SQUARE,   *positions[1], sz),
            ShapeButton(SHAPE_TRIANGLE, *positions[2], sz),
            ShapeButton(SHAPE_DIAMOND,  *positions[3], sz),
        ]

    def _build_ui_buttons(self):
        """Create the four control buttons in the right panel."""
        bx     = 720    # left edge of buttons
        bw     = 150
        bh     = 44
        gap    = 14
        start_y = 250

        colours = [BTN_START, BTN_REPLAY, BTN_RESET, BTN_QUIT]
        labels  = ["START GAME", "REPLAY SEQ", "RESET GAME", "QUIT"]
        self.ui_buttons = []
        for i, (lbl, col) in enumerate(zip(labels, colours)):
            rect = pygame.Rect(bx, start_y + i * (bh + gap), bw, bh)
            self.ui_buttons.append(UIButton(rect, lbl, col, self.font_btn))

        # Convenient references
        self.btn_start  = self.ui_buttons[0]
        self.btn_replay = self.ui_buttons[1]
        self.btn_reset  = self.ui_buttons[2]
        self.btn_quit   = self.ui_buttons[3]

    # -----------------------------------------------------------------------
    # Game state management
    # -----------------------------------------------------------------------

    def _reset_game_state(self):
        """Reset everything back to the initial idle state."""
        self.state         = STATE_IDLE
        self.sequence      = []         # list of SHAPE_* ids
        self.player_index  = 0          # how far into the sequence the player is
        self.level         = 0
        self.score         = 0
        self.status_msg    = "Press START GAME to begin!"
        self.status_colour = TEXT_LIGHT

        # Flash animation state
        self.flash_index   = 0          # which step in the sequence we're showing
        self.flash_phase   = "pre"      # pre | on | off | done
        self.flash_timer   = 0          # ms counter for current phase
        self.flash_speed   = 1.0        # multiplier – increases with level

        # Clear any active shape flash
        for sb in self.shape_buttons:
            sb.flashing    = False
            sb.flash_alpha = 255

        # Timed state (success / gameover overlay)
        self.timed_timer   = 0
        self.timed_next    = None       # state to transition into after timer

    # -----------------------------------------------------------------------
    # Starting & sequencing
    # -----------------------------------------------------------------------

    def _start_game(self):
        """Begin a fresh game: level 1, one-shape sequence."""
        self.sequence     = []
        self.level        = 1
        self.score        = 0
        self._add_shape_to_sequence()
        self._begin_flash_sequence()

    def _add_shape_to_sequence(self):
        """Append a random shape to the sequence."""
        self.sequence.append(random.randint(0, 3))

    def _begin_flash_sequence(self):
        """Start playing the current sequence."""
        self.state        = STATE_FLASHING
        self.flash_index  = 0
        self.flash_phase  = "pre"
        self.flash_timer  = 0
        # Speed increases slightly each level (capped)
        self.flash_speed  = min(2.0, 1.0 + (self.level - 1) * 0.08)
        self.status_msg    = f"Watch the sequence… (Level {self.level})"
        self.status_colour = TEXT_LIGHT
        for sb in self.shape_buttons:
            sb.flashing    = False
            sb.flash_alpha = 0

    # -----------------------------------------------------------------------
    # Flash animation update  (called every frame)
    # -----------------------------------------------------------------------

    def _update_flash(self, dt_ms: float):
        """Advance the flash animation state machine."""
        if self.state != STATE_FLASHING:
            return

        on_ms  = FLASH_ON_MS  / self.flash_speed
        off_ms = FLASH_OFF_MS / self.flash_speed
        pre_ms = PRE_DELAY_MS / self.flash_speed

        self.flash_timer += dt_ms

        if self.flash_phase == "pre":
            # Pause before we start showing shapes
            if self.flash_timer >= pre_ms:
                self.flash_timer = 0
                self.flash_phase = "on"
                self._activate_flash(self.flash_index)

        elif self.flash_phase == "on":
            # Shape is lit up – animate alpha
            progress = min(1.0, self.flash_timer / on_ms)
            # Pulse: rise then fall
            if progress < 0.5:
                alpha = int(progress * 2 * 255)
            else:
                alpha = int((1.0 - (progress - 0.5) * 2) * 255)
            sb = self.shape_buttons[self.sequence[self.flash_index]]
            sb.flash_alpha = max(40, alpha)

            if self.flash_timer >= on_ms:
                self.flash_timer = 0
                self.flash_phase = "off"
                self._deactivate_flash(self.flash_index)

        elif self.flash_phase == "off":
            if self.flash_timer >= off_ms:
                self.flash_timer  = 0
                self.flash_index += 1
                if self.flash_index >= len(self.sequence):
                    # Sequence finished – player's turn
                    self.flash_phase   = "done"
                    self.state         = STATE_INPUT
                    self.player_index  = 0
                    self.status_msg    = "Your turn!  Click the shapes in order."
                    self.status_colour = (100, 220, 255)
                else:
                    self.flash_phase = "on"
                    self._activate_flash(self.flash_index)

    def _activate_flash(self, index: int):
        sb = self.shape_buttons[self.sequence[index]]
        sb.flashing    = True
        sb.flash_alpha = 255

    def _deactivate_flash(self, index: int):
        sb = self.shape_buttons[self.sequence[index]]
        sb.flashing    = False
        sb.flash_alpha = 0

    # -----------------------------------------------------------------------
    # Player input handling
    # -----------------------------------------------------------------------

    def _handle_shape_click(self, shape_id: int):
        """Process a player's click on a shape button during STATE_INPUT."""
        if self.state != STATE_INPUT:
            return

        expected = self.sequence[self.player_index]

        # Brief visual feedback – flash the clicked shape once
        sb = self.shape_buttons[shape_id]
        sb.flashing    = True
        sb.flash_alpha = 255

        if shape_id == expected:
            self.player_index += 1
            self.score += 10

            if self.player_index >= len(self.sequence):
                # Completed the full sequence → success!
                self.level  += 1
                self.score  += 50  # bonus
                if self.score > self.best_score:
                    self.best_score = self.score
                    save_best_score(self.best_score)
                self.status_msg    = (
                    f"✓ Correct!  Level {self.level} – well done!"
                )
                self.status_colour = (80, 255, 120)
                self.state         = STATE_SUCCESS
                self.timed_timer   = 0
                self.timed_next    = "next_level"
            else:
                self.status_msg    = (
                    f"✓  {self.player_index}/{len(self.sequence)} correct…"
                )
                self.status_colour = (80, 255, 120)
        else:
            # Wrong shape
            self.status_msg    = (
                f"✗ Wrong!  Expected {SHAPE_NAMES[expected]}."
            )
            self.status_colour = (255, 80, 80)
            self.state         = STATE_GAMEOVER
            self.timed_timer   = 0
            self.timed_next    = "gameover"
            if self.score > self.best_score:
                self.best_score = self.score
                save_best_score(self.best_score)

    # -----------------------------------------------------------------------
    # Timed state update
    # -----------------------------------------------------------------------

    def _update_timed_state(self, dt_ms: float):
        """Handle the auto-advance after SUCCESS or GAMEOVER."""
        if self.state not in (STATE_SUCCESS, STATE_GAMEOVER):
            return

        # Keep the clicked shape visible briefly
        for sb in self.shape_buttons:
            if sb.flashing:
                sb.flash_alpha = max(0, sb.flash_alpha - int(dt_ms * 0.8))
                if sb.flash_alpha == 0:
                    sb.flashing = False

        limit = SUCCESS_MS if self.state == STATE_SUCCESS else GAMEOVER_MS
        self.timed_timer += dt_ms

        if self.timed_timer >= limit and self.timed_next is not None:
            next_action = self.timed_next
            self.timed_next = None      # consume so we only fire once
            if next_action == "next_level":
                self._add_shape_to_sequence()
                self._begin_flash_sequence()
            # "gameover" → stay in STATE_GAMEOVER; nothing else to do

    # -----------------------------------------------------------------------
    # Main loop
    # -----------------------------------------------------------------------

    def run(self):
        running = True
        prev_time = pygame.time.get_ticks()

        while running:
            now    = pygame.time.get_ticks()
            dt_ms  = now - prev_time
            prev_time = now

            # ---- Events ------------------------------------------------
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                # Control buttons
                if self.btn_start.is_clicked(event):
                    if self.state in (STATE_IDLE, STATE_GAMEOVER):
                        self._start_game()
                    elif self.state == STATE_INPUT:
                        # Allow restart during input too
                        self._start_game()

                elif self.btn_replay.is_clicked(event):
                    if self.state == STATE_INPUT and len(self.sequence) > 0:
                        self._begin_flash_sequence()

                elif self.btn_reset.is_clicked(event):
                    self._reset_game_state()

                elif self.btn_quit.is_clicked(event):
                    running = False

                # Shape button clicks (only allowed during INPUT phase)
                elif (event.type == pygame.MOUSEBUTTONDOWN
                      and event.button == 1
                      and self.state == STATE_INPUT):
                    for sb in self.shape_buttons:
                        if sb.contains(event.pos):
                            self._handle_shape_click(sb.shape_id)
                            break

            # ---- Update ------------------------------------------------
            self._update_flash(dt_ms)
            self._update_timed_state(dt_ms)

            # ---- Draw --------------------------------------------------
            self._draw(mouse_pos)

            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

    # -----------------------------------------------------------------------
    # Drawing
    # -----------------------------------------------------------------------

    def _draw(self, mouse_pos):
        draw_gradient_background(self.screen)

        self._draw_title()
        self._draw_shape_area()
        self._draw_shape_labels()
        self._draw_info_panel()
        self._draw_control_buttons(mouse_pos)
        self._draw_status_bar()

        if self.state == STATE_GAMEOVER and self.timed_timer >= GAMEOVER_MS:
            self._draw_gameover_overlay()

        pygame.display.flip()

    def _draw_title(self):
        txt = self.font_title.render("SHAPE SEQUENCE MEMORY GAME",
                                     True, (180, 210, 255))
        self.screen.blit(txt, txt.get_rect(centerx=WINDOW_WIDTH // 2, top=18))
        # Decorative underline
        uw = txt.get_width() + 40
        ux = WINDOW_WIDTH // 2 - uw // 2
        pygame.draw.line(self.screen, PANEL_BORDER,
                         (ux, 60), (ux + uw, 60), 2)

    def _draw_shape_area(self):
        """Draw the dark panel behind the shapes, then each shape button."""
        area = pygame.Rect(30, 75, 650, 560)
        panel = pygame.Surface(area.size, pygame.SRCALPHA)
        panel.fill((15, 30, 70, 180))
        self.screen.blit(panel, area.topleft)
        pygame.draw.rect(self.screen, PANEL_BORDER, area, 2, border_radius=12)

        for sb in self.shape_buttons:
            sb.draw(self.screen)

    def _draw_shape_labels(self):
        """Draw a small label beneath each shape button."""
        labels = ["Red Circle", "Blue Square", "Green Triangle", "Yellow Diamond"]
        for sb, label in zip(self.shape_buttons, labels):
            txt = self.font_small.render(label, True, TEXT_DIM)
            self.screen.blit(txt,
                             txt.get_rect(centerx=sb.cx, top=sb.cy + sb.size + 6))

    def _draw_info_panel(self):
        """Draw the stats panel on the right side."""
        panel_rect = pygame.Rect(695, 75, 185, 155)
        panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        panel.fill((15, 30, 70, 200))
        self.screen.blit(panel, panel_rect.topleft)
        pygame.draw.rect(self.screen, PANEL_BORDER,
                         panel_rect, 2, border_radius=8)

        stats = [
            ("Level",    str(self.level)),
            ("Score",    str(self.score)),
            ("Best",     str(self.best_score)),
            ("Seq Len",  str(len(self.sequence))),
        ]
        x = panel_rect.left + 14
        y = panel_rect.top  + 12
        for label, value in stats:
            lbl_surf = self.font_small.render(label + ":", True, TEXT_DIM)
            val_surf = self.font_medium.render(value, True, WHITE)
            self.screen.blit(lbl_surf, (x, y))
            self.screen.blit(val_surf, (x + 80, y - 1))
            y += 34

    def _draw_control_buttons(self, mouse_pos):
        # Determine which buttons are enabled
        can_start  = self.state in (STATE_IDLE, STATE_GAMEOVER, STATE_INPUT)
        can_replay = self.state == STATE_INPUT and len(self.sequence) > 0
        can_reset  = True
        can_quit   = True

        enabled = [can_start, can_replay, can_reset, can_quit]
        for btn, en in zip(self.ui_buttons, enabled):
            btn.draw(self.screen, mouse_pos, enabled=en)

        # Section label
        lbl = self.font_small.render("CONTROLS", True, TEXT_DIM)
        self.screen.blit(lbl, lbl.get_rect(
            centerx=self.btn_start.rect.centerx,
            bottom=self.btn_start.rect.top - 8))

    def _draw_status_bar(self):
        """Draw the status message at the bottom of the shape area."""
        bar = pygame.Rect(30, 620, 650, 44)
        panel = pygame.Surface(bar.size, pygame.SRCALPHA)
        panel.fill((10, 20, 55, 200))
        self.screen.blit(panel, bar.topleft)
        pygame.draw.rect(self.screen, PANEL_BORDER, bar, 2, border_radius=6)

        txt = self.font_medium.render(self.status_msg, True, self.status_colour)
        # Clip text to bar width
        if txt.get_width() > bar.width - 20:
            txt = self.font_small.render(self.status_msg, True,
                                         self.status_colour)
        self.screen.blit(txt, txt.get_rect(center=bar.center))

    def _draw_gameover_overlay(self):
        """Semi-transparent overlay for the game-over screen."""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 5, 30, 190))
        self.screen.blit(overlay, (0, 0))

        # Box
        box = pygame.Rect(150, 220, 600, 240)
        pygame.draw.rect(self.screen, (40, 10, 20), box, border_radius=16)
        pygame.draw.rect(self.screen, (200, 60, 60), box, 3, border_radius=16)

        go_txt  = self.font_large.render("GAME OVER", True, (255, 80, 80))
        sc_txt  = self.font_medium.render(
            f"Score: {self.score}   Best: {self.best_score}", True, WHITE)
        hint    = self.font_small.render(
            "Press START GAME to play again, or RESET GAME to restart.",
            True, TEXT_DIM)

        self.screen.blit(go_txt,  go_txt.get_rect(centerx=WINDOW_WIDTH//2,
                                                   top=box.top + 30))
        self.screen.blit(sc_txt,  sc_txt.get_rect(centerx=WINDOW_WIDTH//2,
                                                   top=box.top + 90))
        self.screen.blit(hint,    hint.get_rect(centerx=WINDOW_WIDTH//2,
                                                top=box.top + 150))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    game = Game()
    game.run()
