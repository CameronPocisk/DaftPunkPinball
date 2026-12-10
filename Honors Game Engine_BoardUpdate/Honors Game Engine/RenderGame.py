# Making a seperate file here so that I can eventually render the game to be super cool!
# This is also where I aim to add some of the sound effects / music
import pygame

# FLAGS
DEBUG_BKG = False

# Asset setup

# Backgrounds
LOGO_FLASH_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/IdleGif.gif"),(1280,720))
HELMET_FRAME_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/MainModeGif.gif"),(1280,720))
DANCING_HELMETS_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/PyramidModeGif.gif"),(1280,720))
BLUR_RED_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/DaftPunkColorfulGif.gif"),(1280,720))
GREY_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/greyBkg.png"),(1280,720))
FINAL_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/RealPixelated.gif"),(1280,720))
FINAL_BKG_SMALL = pygame.transform.scale(pygame.image.load("./Background_Images/SmallerPixelated.gif"),(1280,720))

# Fonts
DAFT_FONT = pygame.font.Font('DaftFont.ttf', 72)
DAFT_SMALL_FONT = pygame.font.Font('DaftFont.ttf', 28)
HBFS_FONT = pygame.font.Font('DaftFont.ttf', 72)
SCORE_FONT = pygame.font.Font('Akira.otf', 84)
PLAYER_NAME_FONT = pygame.font.Font('Akira.otf', 32)

# Colors
DAFT_BLACK = (9, 9, 12)
DAFT_CHILL_RED = (224, 146, 133)
DAFT_RED_POP = (198, 37, 58)
DAFT_BLUE_CHILL = (76, 191, 231)
DAFT_ICE_BLUE = (192, 233, 237)
DAFT_BLUE_POP = (28, 103, 189)
DAFT_YELLOW_POP = (242, 205, 19)
DAFT_DARK_TEAL = (88, 115, 112)
DAFT_ORANGE = (235, 82, 4)

HBSF_COLORS = [DAFT_ORANGE, DAFT_BLUE_POP, DAFT_RED_POP, DAFT_YELLOW_POP]


# Sounds 
# EX: pygame.mixer.Sound('blaster.wav')

# Goals for the rendering: 

#  TODO: Configure the game scene 

class gameScene:
    def __init__(self):
        print('Creating game scene instance')
        self.currentScore = 0
        self.newScore = 0
        self.currentBackground = FINAL_BKG
        self.hbfsProgress = None
        self.tronProgress = None
        self.ballsLeft = 0

        # I think I should gave/display something for the reunion progress
    
    def render(self, screen=None, score=0, hbfsProgress=None, tronProgress=None, ballsLeft=0):
        if screen is None:
            screen = pygame.display.get_surface()
        if screen is None:
            raise RuntimeError("Create the Pygame display before rendering the game scene")
        
        # Update the render class values
        self.newScore = score
        self.hbfsProgress = hbfsProgress
        self.tronProgress = tronProgress
        self.ballsLeft = ballsLeft

        # Render accordingly
        self.renderBackground(screen)

    def renderBackground(self, screen):
        screen.blit(self.currentBackground, (0, 0))

    def renderClass():
        print("rendering the game based on the input")


_game_scene = None
_balls_remaining = None


def render(screen=None, score=0, hbfsProgress=None, tronProgress=None, ballsLeft=0):
    """Render one frame into the existing Pygame window."""
    global _game_scene
    if _game_scene is None:
        _game_scene = gameScene()
    _game_scene.render(screen, score, hbfsProgress, tronProgress, ballsLeft)


def render_score(screen, score):
    """Draw the current player score at the top center of the screen."""
    # Also want the player to be at the top
    score_surface = PLAYER_NAME_FONT.render(str("Player 1"), True, DAFT_DARK_TEAL)
    score_rect = score_surface.get_rect(midtop=(screen.get_width() // 2, 20))
    screen.blit(score_surface, score_rect)
    
    # We want our score to be large / fun!
    adjustedScore = score * 1000
    scoreString = format(round(adjustedScore), ",")
    score_surface = SCORE_FONT.render(str(scoreString), True, DAFT_BLUE_POP)
    score_rect = score_surface.get_rect(midtop=(screen.get_width() // 2, 50))
    screen.blit(score_surface, score_rect)


def render_balls_remaining(screen, balls_remaining):
    """Draw the number of balls remaining in the top-left corner."""
    if _balls_remaining is not None:
        balls_remaining = _balls_remaining
    balls_surface = DAFT_SMALL_FONT.render(
        f"BALLS LEFT: {balls_remaining}", True, DAFT_CHILL_RED
    )
    screen.blit(balls_surface, (20, 16))


def set_balls_remaining(balls_remaining):
    """Store the rules mode's ball count for the main display loop."""
    global _balls_remaining
    _balls_remaining = max(0, balls_remaining)


def renderHBFS(screen, progress):
    """Draw the vertical HBFS progress indicator on the left side."""
    match getattr(progress, "name", str(progress)):
        case "HARDER":
            lit_letters = 1
        case "BETTER":
            lit_letters = 2
        case "FASTER":
            lit_letters = 3
        case "STRONGER" | "ACTIVATED":
            lit_letters = 4
        case _:
            lit_letters = 0

    for index, letter in enumerate("HBFS"):
        color = HBSF_COLORS[index] if index < lit_letters else DAFT_DARK_TEAL
        letter_surface = HBFS_FONT.render(letter, True, color)
        hbfsPadding = 70
        if(index == 3):
            hbfsPadding = 64
        letter_rect = letter_surface.get_rect(center=(62, 270 + index * hbfsPadding))
        screen.blit(letter_surface, letter_rect)


class HBFSAnimation:
    """One-frame animation that draws the current HBFS state after the background."""
    def __init__(self, mode_vars):
        self.mode_vars = mode_vars

    def update(self, screen):
        renderHBFS(screen, self.mode_vars.HBFS_progress)
        return True


def renderTron(screen, progress):
    """Draw five blue progress blocks on the right side of the screen."""
    dark_blue = DAFT_BLUE_POP
    light_blue = DAFT_BLUE_CHILL
    colors = [
        tuple(
            round(dark_blue[channel] + (light_blue[channel] - dark_blue[channel]) * step / 4)
            for channel in range(3)
        )
        for step in range(5)
    ]
    try:
        lit_blocks = max(0, min(5, int(progress)))
    except (TypeError, ValueError):
        lit_blocks = 0

    screen_width = screen.get_width()
    block = pygame.Rect(screen_width - 66, 260, 38, 22)
    for index, color in enumerate(colors):
        block.y = 260 + index * 34
        if index >= len(colors) - lit_blocks:
            pygame.draw.rect(screen, color, block)
        else:
            pygame.draw.rect(screen, color, block, width=2)


class TronAnimation:
    """One-frame animation that draws the current TRON progress after the background."""
    def __init__(self, mode_vars):
        self.mode_vars = mode_vars

    def update(self, screen):
        renderTron(screen, self.mode_vars.tron_progress)
        return True


def RenderGame():
    """Compatibility entry point for rendering the default game scene."""
    render()
