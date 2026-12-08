# Making a seperate file here so that I can eventually render the game to be super cool!
# This is also where I aim to add some of the sound effects / music
import pygame
import MainModeStates

# FLAGS
DEBUG_BKG = False


# Asset setup

# Backgrounds
LOGO_FLASH_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/IdleGif.gif"),(1280,720))
HELMET_FRAME_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/MainModeGif.gif"),(1280,720))
DANCING_HELMETS_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/PyramidModeGif.gif"),(1280,720))
BLUR_RED_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/DaftPunkColorfulGif.gif"),(1280,720))
GREY_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/greyBkg.png"),(1280,720))

# Fonts
DAFT_FONT = pygame.font.Font('DaftFont.ttf', 72)


# Colors
DAFT_BLACK = (9, 9, 12)
DAFT_CHILL_RED = (224, 146, 133)
DAFT_RED_POP = (198, 37, 58)
DAFT_BLUE_CHILL = (76, 191, 231)
DAFT_ICE_BLUE = (192, 233, 237)
DAFT_BLUE_POP = (28, 103, 189)
DAFT_YELLOW_POP = (242, 205, 19)
DAFT_DARK_TEAL = (88, 115, 112)


# Goals for the rendering: 

#  TODO: Configure the game scene 

class gameScene:
    def __init__(self):
        print('Creating game scene instance')

    def defineBackground():
        # Can I bring the mode setup in from honors rules and match them here?
        print("Configuring backgrounds based on modes")


def RenderGame():
    print("Rendering the game")
