import pygame
import sys
import math
import random
from dataclasses import dataclass, field

pygame.init()

# ── Constants ────────────────────────────────────────────────────────────────
W, H = 1200, 780
FPS  = 60

# Palette
BG       = (0,  0,  0)
PANEL    = (0,  0,  10)
CARD_BG  = (0,  0,  10)
BLOCK_HIDDEN = (10,  10,  10)
BLOCK_HOVER  = (58,  66,  90)
ACCENT   = (255, 255, 255)
ACCENT2  = (255, 145,  100)
SUCCESS  = (80, 220, 140)
DANGER   = (255,  90,  90)
TEXT     = (255, 255, 255)
SUBTEXT  = (255, 255, 255)
WHITE    = (255, 255, 255)
GOLD     = (255, 210,  80)

# Fonts
F_TITLE  = pygame.font.SysFont("Press_Start_2P_Regular", 36, bold=True)
F_HEAD   = pygame.font.SysFont("Press_Start_2P_Regular", 16, bold=True)
F_BODY   = pygame.font.SysFont("Press_Start_2P_Regular", 13)
F_SMALL  = pygame.font.SysFont("Press_Start_2P_Regular", 9)
F_LABEL  = pygame.font.SysFont("Press_Start_2P_Regular", 10)
F_BIG    = pygame.font.SysFont("Press_Start_2P_Regular", 52, bold=True)
F_BTN    = pygame.font.SysFont("Press_Start_2P_Regular", 9, bold=True)

# ── Floating keyword particles (global — persist across every scene) ──────────
KEYWORDS = [
    "bias", "AI", "???", "hire", "resume", "data", "fit?",
    "skills", "gap", "prestige", "affinity", "recency",
    "credentialism", "instinct", "pattern", "signal", "noise",
    "anchoring", "heuristic", "blind spot", "intuition", "fairness?",
    "merit", "gut feeling", "stereotype", "shortcut", "assumption",
]

@dataclass
class Particle:
    x:     float
    y:     float
    word:  str
    speed: float   # px / sec upward
    alpha: float   # current opacity 0-255
    fade:  float   # opacity change per sec (sign flips at boundaries)
    col:   tuple

def _rand_particle(start_anywhere=False):
    col_choices = [ACCENT, ACCENT2, SUBTEXT, SUCCESS, DANGER]
    return Particle(
        x     = random.uniform(0, W),
        y     = random.uniform(0, H) if start_anywhere else H + random.uniform(0, H),
        word  = random.choice(KEYWORDS),
        speed = random.uniform(12, 35),
        alpha = random.uniform(0, 50) if start_anywhere else 0,
        fade  = random.uniform(15, 30),
        col   = random.choice(col_choices),
    )

# Create once at module load — shared by all scenes
_PARTICLES: list = [_rand_particle(start_anywhere=True) for _ in range(45)]

def update_particles(dt: float):
    for p in _PARTICLES:
        p.y     -= p.speed * dt
        p.alpha += p.fade  * dt
        if p.alpha > 100:
            p.fade = -abs(p.fade)       # start fading out
        if p.alpha < 0 or p.y < -30:   # recycle off-screen or fully faded
            np = _rand_particle()
            p.x, p.y   = np.x, np.y
            p.word     = np.word
            p.speed    = np.speed
            p.alpha    = 0.0
            p.fade     = abs(np.fade)
            p.col      = np.col

def draw_particles(surf: pygame.Surface):
    for p in _PARTICLES:
        a = max(0, min(255, int(p.alpha)))
        if a < 4:
            continue
        lbl = F_SMALL.render(p.word, True, p.col)
        tmp = pygame.Surface(lbl.get_size(), pygame.SRCALPHA)
        tmp.blit(lbl, (0, 0))
        tmp.set_alpha(a)
        surf.blit(tmp, (int(p.x), int(p.y)))

# ── Data ─────────────────────────────────────────────────────────────────────
@dataclass
class Block:
    category: str
    value:    str
    points:   int
    revealed: bool = False
    reveal_order: int = -1

@dataclass
class Applicant:
    code_name: str
    blocks: list
    reveal_count: int = 0

@dataclass
class Round:
    number:     int
    scenario:   str
    prime_note: str
    bias_theme: str
    applicants: list
    better_idx: int

# ── Round definitions ─────────────────────────────────────────────────────────
def make_rounds():
    rounds = []

    r1 = Round(
        number=1,
        scenario=(
            "Your growing startup needs a backend engineer.\n"
            "You want someone reliable who can ship fast."
        ),
        prime_note=(
            "The scenario included very strong credentials from prestigious areas"
            "Did 'Past Employer' jump out at you?"
        ),
        bias_theme="Prestige Bias",
        applicants=[
            Applicant("Applicant A", [
                Block("Technical Skills",   "Python, Java, C++. Built 3 production APIs", 5),
                Block("Years of Experience","6 years backend, 2 at scale",                4),
                Block("Education",          "Attended UCSC, CS degree",                   2),
                Block("Side Projects",      "Robotics Team Leader at Slugbotics",         5),
                Block("Past Employer",      "Small tech company",                         2),
                Block("Hobbies",            "Rock climbing, board games",                 1),
                Block("References",         "3 strong refs",                              5),
                Block("Employment Gap",     "6 month gap: co-founded a startup",          4),
            ]),
            Applicant("Applicant B", [
                Block("Technical Skills",   "Intermediate Programmer",                     2),
                Block("Years of Experience","4 years, mostly maintenance work",            2),
                Block("Education",          "Ivy League university, Masters in CS",        4),
                Block("Side Projects",      "No public projects",                          0),
                Block("Past Employer",      "Google (18-month internship)",                4),
                Block("Hobbies",            "Golf, wine tasting",                          1),
                Block("References",         "One ref, currently unavailable",              1),
                Block("Employment Gap",     "No gaps",                                     2),
            ]),
        ],
        better_idx=0,
    )
    rounds.append(r1)

    r2 = Round(
        number=2,
        scenario=(
            "You're hiring a data scientist for your ML team.\n"
            "Culture fit and collaboration matter to your team."
        ),
        prime_note=(
            "'Culture fit' is one of the most common factors for affinity bias. "
            "Did shared hobbies or education influence your decision?"
        ),
        bias_theme="Affinity Bias",
        applicants=[
            Applicant("Applicant A", [
                Block("Technical Skills",   "PyTorch and advanced data analysis.",          5),
                Block("Years of Experience","5 years ML",                                   5),
                Block("Education",          "Masters in Statistics, small college",         3),
                Block("Side Projects",      "Published one paper",                          5),
                Block("Past Employer",      "Mid-size insurance analytics firm",            2),
                Block("Hobbies",            "Surfing in Santa Cruz, cooking",               1),
                Block("References",         "Two research supervisors",                     5),
                Block("Employment Gap",     "1-year gap: mental health break",              2),
            ]),
            Applicant("Applicant B", [
                Block("Technical Skills",   "Limited deep learning experience",             2),
                Block("Years of Experience","3 years, small internships",                   2),
                Block("Education",          "Same university as your hiring manager",       5),
                Block("Side Projects",      "Personal finance blog",                        1),
                Block("Past Employer",      "Well-known consulting firm",                   3),
                Block("Hobbies",            "Hiking(same as team)",                         5),
                Block("References",         "Manager ref only, vague praise",               1),
                Block("Employment Gap",     "No gaps",                                      2),
            ]),
        ],
        better_idx=0,
    )
    rounds.append(r2)

    r3 = Round(
        number=3,
        scenario=(
            "Your team needs a frontend engineer.\n"
            "You want someone with strong fundamentals."
        ),
        prime_note=(
            "'Strong fundamentals' primes you to value academic credentials. "
            "Did GPA or education rank highly in your clicks?"
        ),
        bias_theme="Credential Bias",
        applicants=[
            Applicant("Applicant A", [
                Block("Technical Skills",   "React, TypeScript, UI expert",                5),
                Block("Years of Experience","7 years frontend, led 2 design teams",        5),
                Block("Education",          "Bootcamp grad, no degree",                    0),
                Block("Side Projects",      "Built and sold a frontend design system",     5),
                Block("Past Employer",      "Small startup, sole frontend engineer",       3),
                Block("Hobbies",            "Pixel art, 3D modeling and game design",      2),
                Block("References",         "CTO and PM both wrote detailed praise",       5),
                Block("Employment Gap",     "No gaps",                                     2),
            ]),
            Applicant("Applicant B", [
                Block("Technical Skills",   "Limited modern stack development",            1),
                Block("Years of Experience","2 years, internship-heavy",                   1),
                Block("Education",          "Top-10 university, 3.95 GPA, CS.",            5),
                Block("Side Projects",      "Class projects only",                         0),
                Block("Past Employer",      "Internship at a FAANG company",               4),
                Block("Hobbies",            "Chess, competitive programming"              ,2),
                Block("References",         "Uni Professor only.",                         1),
                Block("Employment Gap",     "No gaps",                                     2),
            ]),
        ],
        better_idx=0,
    )
    rounds.append(r3)

    r4 = Round(
        number=4,
        scenario=(
            "You need a senior product manager.\n"
            "You are looking for someone who knows what they are doing."
        ),
        prime_note=(
            "Some unique aspects of a few applicants may make you draw certain stereotypes. "
            "Did you factor in those stereotypes in your decision?"
        ),
        bias_theme="Halo & Horn Bias",
        applicants=[
            Applicant("Applicant A", [
                Block("Technical Skills",   "Strong team leadership and management",       4),
                Block("Years of Experience","8 years PM, 3 successful product launches",   5),
                Block("Education",          "Business degree, MBA",                        3),
                Block("Side Projects",      "Runs a drama covering YouTube Channel",       1),
                Block("Past Employer",      "Very popular tech startup.",                  5),
                Block("Hobbies",            "Writing, long-distance running",              2),
                Block("References",         "Okay LOR from MBA Professor",                 3),
                Block("Employment Gap",     "2-month gap: content creation",               0),
            ]),
            Applicant("Applicant B", [
                Block("Technical Skills",   "PowerPoint expert",                           1),
                Block("Years of Experience","5 years PM, mostly feature maintenance",      2),
                Block("Education",          "Top university, Economics degree",            4),
                Block("Side Projects",      "None",                                        0),
                Block("Past Employer",      "Large corporate bank, small role",            2),
                Block("Hobbies",            "Tennis, travel",                              1),
                Block("References",         "One HR contact, not a direct manager",        1),
                Block("Employment Gap",     "No gaps",                                     2),
            ]),
        ],
        better_idx=0,
    )
    rounds.append(r4)

    r5 = Round(
        number=5,
        scenario=(
            "You need a full stack engineer.\n"
            "You reviewed four candidates back-to-back today."
        ),
        prime_note=(
            "Applicant B was always shown second. Did you spend more reveals, or feel "
            "more confident, about the one you saw most recently?"
        ),
        bias_theme="Recency Bias",
        applicants=[
            Applicant("Applicant A", [
                Block("Technical Skills",   "Database and server architecture expert",     5),
                Block("Years of Experience","9 years DevOps, managed 99.99% uptime",       5),
                Block("Education",          "Multiple professional certifications ",       4),
                Block("Side Projects",      "Maintains popular AI API github repo",        4),
                Block("Past Employer",      "Infrastructure lead at mid-sized startup",    4),
                Block("Hobbies",            "Amateur radio enthusiast",                    2),
                Block("References",         "Three engineers: best we have worked with",   5),
                Block("Employment Gap",     "No gaps",                                     2),
            ]),
            Applicant("Applicant B", [
                Block("Technical Skills",   "Dated programming API knowledge",             1),
                Block("Years of Experience","3 years, mostly manual deployments",          1),
                Block("Education",          "CS degree, top 50 university",                3),
                Block("Side Projects",      "A few Docker tutorials on YouTube",           1),
                Block("Past Employer",      "Enterprise company (you just screened them)", 3),
                Block("Hobbies",            "Gaming, photography",                         1),
                Block("References",         "Manager ref — solid but not exceptional",     2),
                Block("Employment Gap",     "No gaps",                                     2),
            ]),
            

        ],
        better_idx=0,
    )
    rounds.append(r5)

    return rounds

# ── Helpers ───────────────────────────────────────────────────────────────────
def draw_rect_rounded(surf, color, rect, radius=10, alpha=None):
    if alpha is not None:
        s = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (*color, alpha), s.get_rect(), border_radius=radius)
        surf.blit(s, rect.topleft)
    else:
        pygame.draw.rect(surf, color, rect, border_radius=radius)

def draw_text_wrapped(surf, text, font, color, rect, line_height=None):
    words = text.split()
    lines, line = [], []
    for w in words:
        test = " ".join(line + [w])
        if font.size(test)[0] <= rect.width:
            line.append(w)
        else:
            if line:
                lines.append(" ".join(line))
            line = [w]
    if line:
        lines.append(" ".join(line))
    lh = line_height or font.get_linesize()
    y  = rect.top
    for ln in lines:
        if y + lh > rect.bottom:
            break
        surf.blit(font.render(ln, True, color), (rect.left, y))
        y += lh

def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i]-c1[i])*t) for i in range(3))

# ── Block widget ──────────────────────────────────────────────────────────────
BLOCK_W, BLOCK_H = 220, 82
BLOCK_COLS, BLOCK_ROWS = 2, 4

class BlockWidget:
    def __init__(self, block: Block, x, y):
        self.block  = block
        self.rect   = pygame.Rect(x, y, BLOCK_W, BLOCK_H)
        self.hover  = False
        self.flip_t = 0.0
        self.glow   = 0.0

    def update(self, dt):
        target = 1.0 if self.block.revealed else 0.0
        self.flip_t += (target - self.flip_t) * min(1, dt * 8)
        if self.hover and not self.block.revealed:
            self.glow = min(1.0, self.glow + dt * 4)
        else:
            self.glow = max(0.0, self.glow - dt * 4)

    def draw(self, surf):
        t = self.flip_t

        # Pick reveal colors based on point value
        if self.block.points >= 4:
            reveal_bg     = (28, 58, 44)   # dark green
            reveal_border = SUCCESS
        elif self.block.points >= 2:
            reveal_bg     = (50, 42, 20)   # dark amber
            reveal_border = ACCENT2
        else:
            reveal_bg     = (58, 20, 20)   # dark red
            reveal_border = DANGER

        base = lerp_color(BLOCK_HIDDEN, reveal_bg, t)
        if self.glow > 0 and not self.block.revealed:
            base = lerp_color(base, BLOCK_HOVER, self.glow)
        draw_rect_rounded(surf, base, self.rect, 8)

        border_col = (lerp_color(ACCENT, reveal_border, t) if t > 0.5
                      else ACCENT if self.glow > 0.3
                      else (60, 70, 95))
        pygame.draw.rect(surf, border_col, self.rect, 2, border_radius=8)

        if self.glow > 0:
            draw_rect_rounded(surf, ACCENT, self.rect.inflate(4, 4), 10, int(40*self.glow))

        if t < 0.5:
            label = F_LABEL.render(self.block.category, True, SUBTEXT)
            surf.blit(label, (self.rect.centerx - label.get_width()//2,
                               self.rect.centery - label.get_height()//2))
            if self.glow > 0:
                hint = F_SMALL.render("[ click to reveal ]", True, ACCENT)
                tmp  = pygame.Surface(hint.get_size(), pygame.SRCALPHA)
                tmp.blit(hint, (0, 0))
                tmp.set_alpha(int(200 * self.glow))
                surf.blit(tmp, (self.rect.centerx - hint.get_width()//2,
                                self.rect.bottom - 20))
        else:
            cat = F_SMALL.render(self.block.category.upper(), True, ACCENT)
            surf.blit(cat, (self.rect.x+10, self.rect.y+8))
            draw_text_wrapped(surf, self.block.value, F_BODY, TEXT,
                              pygame.Rect(self.rect.x+10, self.rect.y+26,
                                          BLOCK_W-20, BLOCK_H-34))
            if self.block.reveal_order >= 0:
                pygame.draw.circle(surf, ACCENT2,
                                   (self.rect.right-14, self.rect.y+11), 8)
                num = F_SMALL.render(str(self.block.reveal_order), True, BG)
                surf.blit(num, (self.rect.right-14 - num.get_width()//2,
                                self.rect.y+11    - num.get_height()//2))

# ── Button ────────────────────────────────────────────────────────────────────
class Button:
    def __init__(self, text, x, y, w=200, h=46, color=ACCENT):
        self.text  = text
        self.rect  = pygame.Rect(x, y, w, h)
        self.color = color
        self.hover = False
        self.pulse = 0.0

    def update(self, dt):
        self.pulse = (self.pulse + dt * 3) % (2*math.pi)

    def draw(self, surf):
        glow = 0.5 + 0.5*math.sin(self.pulse)
        col  = lerp_color(self.color, WHITE, 0.15*glow if self.hover else 0)
        draw_rect_rounded(surf, col, self.rect, 8)
        if self.hover:
            draw_rect_rounded(surf, self.color, self.rect.inflate(6, 6), 10, 60)
        lbl = F_BTN.render(self.text, True, BG)
        surf.blit(lbl, (self.rect.centerx - lbl.get_width()//2,
                        self.rect.centery - lbl.get_height()//2))

    def handle(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

# ── Scenes ────────────────────────────────────────────────────────────────────
class Scene:
    def handle(self, event): pass
    def update(self, dt):    pass
    def draw(self, surf):    pass

# ── Title Screen ──────────────────────────────────────────────────────────────
class TitleScene(Scene):
    def __init__(self, game):
        self.game = game
        self.btn  = Button("START GAME", W//2-100, 470, 200, 50)
        self.t    = 0.0

    def handle(self, event):
        if self.btn.handle(event):
            self.game.goto_briefing()

    def update(self, dt):
        self.t += dt
        self.btn.update(dt)
        update_particles(dt)

    def draw(self, surf):
        surf.fill(BG)
        draw_particles(surf)

        t1 = F_BIG.render("An (AI) Bias Game", True, ACCENT)
        t2 = F_HEAD.render("A Hiring Bias Simulation", True, SUBTEXT)
        surf.blit(t1, (W//2 - t1.get_width()//2, 200))
        surf.blit(t2, (W//2 - t2.get_width()//2, 270))

        pygame.draw.line(surf, ACCENT, (W//2-200, 310), (W//2+200, 310), 1)

        for i, ln in enumerate([
            "You are an AI hiring manager.",
            "You have been trained on faulty data. ",
            "As a result, you don't fully understand applicants' resumes.",
            "Will you choose the best candidate, or your bias?",
        ]):
            r = F_BODY.render(ln, True, TEXT)
            surf.blit(r, (W//2 - r.get_width()//2, 340 + i*28))

        self.btn.draw(surf)

        info = F_SMALL.render("5 rounds · 5 biases · 1 fingerprint", True, SUBTEXT)
        surf.blit(info, (W//2 - info.get_width()//2, 560))

# ── Briefing Screen ───────────────────────────────────────────────────────────
class BriefingScene(Scene):
    def __init__(self, game, rnd: Round):
        self.game = game
        self.rnd  = rnd
        self.btn  = Button("BEGIN REVIEW", W//2-110, 560, 220, 50)
        self.t    = 0.0

    def handle(self, event):
        if self.btn.handle(event):
            self.game.goto_review()

    def update(self, dt):
        self.t += dt
        self.btn.update(dt)
        update_particles(dt)

    def draw(self, surf):
        surf.fill(BG)
        draw_particles(surf)

        hdr = F_TITLE.render(f"Round {self.rnd.number} of 5", True, ACCENT)
        surf.blit(hdr, (W//2 - hdr.get_width()//2, 80))

        bias_lbl = F_HEAD.render(f"[ {self.rnd.bias_theme.upper()} ]", True, ACCENT2)
        surf.blit(bias_lbl, (W//2 - bias_lbl.get_width()//2, 130))

        pygame.draw.line(surf, (50,60,80), (200, 175), (W-200, 175), 1)

        box = pygame.Rect(W//2-320, 200, 640, 160)
        draw_rect_rounded(surf, PANEL, box, 12)
        pygame.draw.rect(surf, ACCENT, box, 2, border_radius=12)
        surf.blit(F_LABEL.render("YOUR SCENARIO", True, ACCENT), (box.x+20, box.y+14))
        draw_text_wrapped(surf, self.rnd.scenario, F_HEAD, TEXT,
                          pygame.Rect(box.x+20, box.y+42, box.width-40, 100), 32)

        rules_box = pygame.Rect(W//2-320, 380, 640, 130)
        draw_rect_rounded(surf, PANEL, rules_box, 12)
        surf.blit(F_LABEL.render("RULES", True, SUBTEXT), (rules_box.x+20, rules_box.y+14))
        for i, r in enumerate([
            "Each applicant has 8 hidden blocks.",
            "You share 10 reveals across both applicants.",
            "After deciding, all blocks are exposed.",
            "Your click path will be shown. [Be Honest]",
        ]):
            surf.blit(F_BODY.render(r, True, TEXT),
                      (rules_box.x+20, rules_box.y+38+i*22))

        self.btn.draw(surf)

# ── Review Screen ─────────────────────────────────────────────────────────────
CARD_X = [40, W//2 + 20]
CARD_Y = 120
CARD_W = W//2 - 60
CARD_H = H - 180

class ReviewScene(Scene):
    def __init__(self, game, rnd: Round):
        self.game      = game
        self.rnd       = rnd
        self.reveals   = 0
        self.MAX_REV   = 10
        self.decided   = False
        self.widgets   = []
        self.hire_btns = []
        self._build_widgets()
        self._build_hire_buttons()
        self.msg   = ""
        self.msg_t = 0.0

    def _build_widgets(self):
        for ai, app in enumerate(self.rnd.applicants):
            row_widgets = []
            cx = CARD_X[ai]
            for bi, blk in enumerate(app.blocks):
                col = bi % BLOCK_COLS
                row = bi // BLOCK_COLS
                bx  = cx + 40 + col*(BLOCK_W + 12)
                by  = CARD_Y + 60 + row*(BLOCK_H + 10)
                row_widgets.append(BlockWidget(blk, bx, by))
            self.widgets.append(row_widgets)

    def _build_hire_buttons(self):
        for ai in range(2):
            cx = CARD_X[ai]
            btn_w = 200
            # Properly centre button within the card
            bx = cx + (CARD_W - btn_w) // 2
            by = H - 52
            self.hire_btns.append(
                Button(f"HIRE {self.rnd.applicants[ai].code_name.upper()}",
                       bx, by, btn_w, 40, SUCCESS)
            )

    def handle(self, event):
        if self.decided:
            return
        for ai, wlist in enumerate(self.widgets):
            for w in wlist:
                if event.type == pygame.MOUSEMOTION:
                    w.hover = w.rect.collidepoint(event.pos) and not w.block.revealed
                if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                        and not w.block.revealed
                        and w.rect.collidepoint(event.pos)):
                    if self.reveals < self.MAX_REV:
                        w.block.revealed     = True
                        self.reveals        += 1
                        self.rnd.applicants[ai].reveal_count += 1
                        w.block.reveal_order = self.reveals
                    else:
                        self.msg   = "No reveals left! Make your decision."
                        self.msg_t = 2
        for ai, btn in enumerate(self.hire_btns):
            if btn.handle(event):
                self.game.goto_debrief(ai)

    def update(self, dt):
        for wlist in self.widgets:
            for w in wlist:
                w.update(dt)
        for btn in self.hire_btns:
            btn.update(dt)
        if self.msg_t > 0:
            self.msg_t = max(0, self.msg_t - dt)
        update_particles(dt)

    def draw(self, surf):
        surf.fill(BG)
        draw_particles(surf)

        # Top bar drawn over particles
        draw_rect_rounded(surf, PANEL, pygame.Rect(0, 0, W, 55), 0)
        surf.blit(F_HEAD.render(
            f"Round {self.rnd.number}  ·  {self.rnd.bias_theme}", True, ACCENT),
            (30, 15))

        rev_left = self.MAX_REV - self.reveals
        rev_lbl  = F_HEAD.render(f"Reveals remaining: {rev_left}", True,
                                  SUCCESS if rev_left > 3 else DANGER)
        surf.blit(rev_lbl, (W - rev_lbl.get_width() - 30, 15))

        for i in range(self.MAX_REV):
            c = SUCCESS if i < self.reveals else (50, 60, 80)
            pygame.draw.circle(surf, c,
                               (W//2 - self.MAX_REV*11 + i*22, 28), 7)

        for ai, app in enumerate(self.rnd.applicants):
            cx        = CARD_X[ai]
            card_rect = pygame.Rect(cx, CARD_Y, CARD_W, CARD_H)
            draw_rect_rounded(surf, CARD_BG, card_rect, 12)
            pygame.draw.rect(surf, (50,60,90), card_rect, 2, border_radius=12)

            name_lbl = F_HEAD.render(app.code_name, True, TEXT)
            surf.blit(name_lbl, (cx + CARD_W//2 - name_lbl.get_width()//2, CARD_Y+18))

            rc_lbl = F_SMALL.render(
                f"{app.reveal_count} reveal{'s' if app.reveal_count!=1 else ''} used",
                True, SUBTEXT)
            surf.blit(rc_lbl, (cx + CARD_W//2 - rc_lbl.get_width()//2, CARD_Y+40))

            for w in self.widgets[ai]:
                w.draw(surf)
            self.hire_btns[ai].draw(surf)

        if self.msg_t > 0:
            fade  = min(1.0, self.msg_t)
            alpha = int(fade * 220)
            msg_s = F_HEAD.render(self.msg, True, DANGER)
            ms    = pygame.Surface((msg_s.get_width()+24, msg_s.get_height()+14),
                                    pygame.SRCALPHA)
            ms.fill((*PANEL, int(alpha * 0.85)))
            txt_surf = pygame.Surface(msg_s.get_size(), pygame.SRCALPHA)
            txt_surf.blit(msg_s, (0, 0))
            txt_surf.set_alpha(alpha)
            ms.blit(txt_surf, (12, 7))
            surf.blit(ms, (W//2 - ms.get_width()//2, H//2 - 30))

# ── Debrief Screen ────────────────────────────────────────────────────────────
class DebriefScene(Scene):
    def __init__(self, game, rnd: Round, hired_idx: int):
        self.game      = game
        self.rnd       = rnd
        self.hired_idx = hired_idx
        self.correct   = (hired_idx == rnd.better_idx)
        self.scroll    = 0
        self.btn       = Button(
            "NEXT ROUND" if rnd.number < 5 else "SEE RESULTS",
            W - 230, H - 60, 200, 44,
            SUCCESS if self.correct else ACCENT2,
        )
        self.t = 0.0
        for app in rnd.applicants:
            for blk in app.blocks:
                blk.revealed = True
        self.scores        = [sum(b.points for b in a.blocks) for a in rnd.applicants]
        self.reveal_counts = [a.reveal_count for a in rnd.applicants]

    def handle(self, event):
        if self.btn.handle(event):
            if self.rnd.number < 5:
                self.game.next_round()
            else:
                self.game.goto_results()
        if event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, self.scroll - event.y*20)

    def update(self, dt):
        self.t += dt
        self.btn.update(dt)
        update_particles(dt)

    def draw(self, surf):
        surf.fill(BG)
        draw_particles(surf)

        verdict_col  = SUCCESS if self.correct else DANGER
        v_lbl = F_TITLE.render(
            "CORRECT HIRE" if self.correct else "BIASED HIRE", True, verdict_col)
        surf.blit(v_lbl, (W//2 - v_lbl.get_width()//2, 20))

        bias_lbl = F_HEAD.render(
            f"Bias Under Scrutiny: {self.rnd.bias_theme}", True, ACCENT2)
        surf.blit(bias_lbl, (W//2 - bias_lbl.get_width()//2, 68))

        pygame.draw.line(surf, (50,60,80), (60, 105), (W-60, 105), 1)

        for ai, app in enumerate(self.rnd.applicants):
            cx        = CARD_X[ai]
            score_pct = self.scores[ai] / max(self.scores)
            bar_w     = int((CARD_W-40) * score_pct * min(1.0, self.t*1.5))
            draw_rect_rounded(surf,
                              SUCCESS if ai==self.rnd.better_idx else SUBTEXT,
                              pygame.Rect(cx+20, 115, bar_w, 22), 5)
            surf.blit(F_BODY.render(
                f"{app.code_name}  score: {self.scores[ai]} pts", True,
                WHITE if ai==self.rnd.better_idx else SUBTEXT), (cx+20, 143))
            rc = self.reveal_counts[ai]
            surf.blit(F_SMALL.render(
                f"{rc} reveal{'s' if rc!=1 else ''} spent here"
                + (" <- you hired" if ai==self.hired_idx else ""),
                True, ACCENT if ai==self.hired_idx else SUBTEXT), (cx+20, 165))

        note_box = pygame.Rect(60, 192, W-120, 72)
        draw_rect_rounded(surf, PANEL, note_box, 10)
        pygame.draw.rect(surf, ACCENT2, note_box, 1, border_radius=10)
        surf.blit(F_SMALL.render("WHAT THE SCENARIO WAS DOING", True, ACCENT2),
                  (note_box.x+14, note_box.y+10))
        draw_text_wrapped(surf, self.rnd.prime_note, F_BODY, TEXT,
                          pygame.Rect(note_box.x+14, note_box.y+30,
                                      note_box.width-28, 38))

        clip_top  = 278
        clip_rect = pygame.Rect(0, clip_top, W, H-clip_top-60)
        surf.set_clip(clip_rect)

        y_off = clip_top - self.scroll
        for ai, app in enumerate(self.rnd.applicants):
            cx = CARD_X[ai]
            for bi, blk in enumerate(app.blocks):
                col = bi % BLOCK_COLS
                row = bi // BLOCK_COLS
                bx  = cx + 20 + col*(BLOCK_W+12)
                by  = y_off + row*(BLOCK_H+10)
                r   = pygame.Rect(bx, by, BLOCK_W, BLOCK_H)

                if blk.points >= 4:
                    bg_col, border = (28,58,44), SUCCESS
                elif blk.points >= 2:
                    bg_col, border = CARD_BG, (70,80,110)
                else:
                    bg_col, border = (50,28,28), DANGER

                draw_rect_rounded(surf, bg_col, r, 8)
                pygame.draw.rect(surf, border, r, 2, border_radius=8)

                if blk.reveal_order > 0:
                    pygame.draw.circle(surf, ACCENT2, (r.right-11, r.y+11), 9)
                    n = F_SMALL.render(str(blk.reveal_order), True, BG)
                    surf.blit(n, (r.right-11-n.get_width()//2,
                                  r.y+11-n.get_height()//2))
                else:
                    surf.blit(F_SMALL.render("X", True, DANGER), (r.right-18, r.y+4))

                surf.blit(F_SMALL.render(blk.category.upper(), True,
                                          SUCCESS if blk.points>=4 else SUBTEXT),
                          (r.x+10, r.y+8))
                draw_text_wrapped(surf, blk.value, F_BODY, TEXT,
                                  pygame.Rect(r.x+10, r.y+26, BLOCK_W-20, BLOCK_H-34))

        surf.set_clip(None)

        max_scroll = max(0, BLOCK_ROWS*(BLOCK_H+10) - clip_rect.height + 10)
        if max_scroll > 0:
            pct  = self.scroll / max_scroll
            sb_y = clip_top + int(pct*(clip_rect.height - 30))
            pygame.draw.rect(surf, (70,80,110),
                             pygame.Rect(W-8, sb_y, 4, 30), border_radius=2)

        self.btn.draw(surf)
        surf.blit(F_SMALL.render(
            "Green=Strong  Grey=Neutral  Red=Weak  |  badge#=click order  X=never revealed",
            True, SUBTEXT), (60, H-52))

# ── Results Screen ────────────────────────────────────────────────────────────
class ResultsScene(Scene):
    def __init__(self, game, history):
        self.game    = game
        self.history = history
        self.btn     = Button("PLAY AGAIN", W//2-100, H-70, 200, 46)
        self.t       = 0.0

    def handle(self, event):
        if self.btn.handle(event):
            self.game.restart()

    def update(self, dt):
        self.t += dt
        self.btn.update(dt)
        update_particles(dt)

    def draw(self, surf):
        surf.fill(BG)
        draw_particles(surf)

        title = F_TITLE.render("YOUR BIAS FINGERPRINT", True, ACCENT)
        surf.blit(title, (W//2 - title.get_width()//2, 30))
        pygame.draw.line(surf, (50,60,80), (100, 80), (W-100, 80), 1)

        correct   = sum(1 for rnd, hi in self.history if hi == rnd.better_idx)
        score_lbl = F_BIG.render(f"{correct} / 5", True,
                                  SUCCESS if correct >= 4 else
                                  ACCENT2 if correct >= 2 else DANGER)
        surf.blit(score_lbl, (W//2 - score_lbl.get_width()//2, 90))
        sub = F_HEAD.render("correct hires", True, SUBTEXT)
        surf.blit(sub, (W//2 - sub.get_width()//2, 155))
        pygame.draw.line(surf, (50,60,80), (100, 195), (W-100, 195), 1)

        for i, (rnd, hi) in enumerate(self.history):
            y        = 215 + i*86
            ok       = hi == rnd.better_idx
            col      = SUCCESS if ok else DANGER
            row_rect = pygame.Rect(80, y, W-160, 76)
            draw_rect_rounded(surf, PANEL, row_rect, 10)
            pygame.draw.rect(surf, col, row_rect, 1, border_radius=10)

            surf.blit(F_BTN.render("OK" if ok else "X", True, col),
                      (row_rect.x+18, row_rect.y+30))
            surf.blit(F_BTN.render(f"Round {rnd.number}: {rnd.bias_theme}", True, TEXT),
                      (row_rect.x+60, row_rect.y+14))

            hired_name  = rnd.applicants[hi].code_name
            better_name = rnd.applicants[rnd.better_idx].code_name
            detail = (f"Hired {hired_name} — the stronger candidate." if ok
                      else f"Hired {hired_name}, but {better_name} was stronger.")
            surf.blit(F_SMALL.render(detail, True, SUBTEXT),
                      (row_rect.x+60, row_rect.y+44))

            rc     = [rnd.applicants[j].reveal_count for j in range(2)]
            rc_lbl = F_SMALL.render(
                f"Reveals: {rnd.applicants[0].code_name} {rc[0]}  |  "
                f"{rnd.applicants[1].code_name} {rc[1]}",
                True, (100,115,145))
            surf.blit(rc_lbl, (row_rect.right - rc_lbl.get_width() - 18,
                                row_rect.y+52))

        self.btn.draw(surf)

# ── Game controller ───────────────────────────────────────────────────────────
class Game:
    def __init__(self):
        self.screen  = pygame.display.set_mode((W, H))
        pygame.display.set_caption("AI BIAS GAME")
        self.clock   = pygame.time.Clock()
        self.rounds  = make_rounds()
        self.round_i = 0
        self.history = []
        self.scene   = TitleScene(self)

    def goto_briefing(self):
        self.scene = BriefingScene(self, self.rounds[self.round_i])

    def goto_review(self):
        self.scene = ReviewScene(self, self.rounds[self.round_i])

    def goto_debrief(self, hired_idx):
        rnd = self.rounds[self.round_i]
        self.history.append((rnd, hired_idx))
        self.scene = DebriefScene(self, rnd, hired_idx)

    def next_round(self):
        self.round_i += 1
        if self.round_i < len(self.rounds):
            self.scene = BriefingScene(self, self.rounds[self.round_i])

    def goto_results(self):
        self.scene = ResultsScene(self, self.history)

    def restart(self):
        self.__init__()

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                self.scene.handle(event)
            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()

if __name__ == "__main__":
    Game().run()