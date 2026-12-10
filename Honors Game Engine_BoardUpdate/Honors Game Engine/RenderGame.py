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
FINAL_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/RealPixelated.gif"),(1280,720))
FINAL_BKG_SMALL = pygame.transform.scale(pygame.image.load("./Background_Images/SmallerPixelated.gif"),(1280,720))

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

# Sounds 
# EX: pygame.mixer.Sound('blaster.wav')

# Goals for the rendering: 

#  TODO: Configure the game scene 

class gameScene:
    def __init__(self):
        print('Creating game scene instance')
        # Calculating the score
        self.currentScore
        self.newScore

        self.currentBackground # Needed?
        self.hbfsProgress
        self.tronProgress
        self.ballsLeft

        # I think I should gave/display something for the reunion progress
    
    def render(self, score, hbfsProgress, tronProgress, ballsLeft):
        
        # Update the render class values
        self.newScore = score
        self.hbfsProgress = hbfsProgress
        self.tronProgress = tronProgress
        self.ballsLeft = ballsLeft

        # Render accordingly
        self.renderBackground()
        self.renderScore()
        self.renderBallsLeft()
        self.renderHbfs()
        self.renderTron()
        pygame.display.flip() # I think this should be here

    def renderScore():
        print("rendering score")

    def renderBackground():
        print("rendering Background")
        screen.blit(FINAL_BKG, (0, 0))
    
    def renderBallsLeft():
        print("rendering balls left")

    def renderHbfs():
        print("rendering hbfs")

    def renderTron():
        print("Rendering Tron")

    def renderClass():
        print("rendering the game based on the input")


def RenderGame():
    print("Rendering the game")
