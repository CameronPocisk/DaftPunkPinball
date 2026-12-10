from asyncio import selector_events
import enum
from telnetlib import GA
import pygame
from multiprocessing import Event
import types
import EventAnimations
from HonorsIndicator import Indicator,HorizontalSweep,SetIndicators,VerticalSweep

DEBUG_MODE = True

# Define event types within the game
# These are used within the rules to check if an event matched a broad class of events.
# This way, you don't have to list every possible shot/event of that type within the if statement.
# For example, you may have a mode which looks for ramp shots, and you have three ramps in your game.
# Instead of listing every possible ramp shot in the if statements, you can just check if the event of a ramp type.
# Events can have more than one type.

# Enum representations of the types of shots
class EventTypes(enum.Enum):

    # Game Specific Events
    MAIN_SHOT = enum.auto() # I use these to qualify modes
    TIME_TICK = enum.auto()
    STANDUP_TARGET = enum.auto() # HBFS shots
    POP_BUMPER = enum.auto() # We have two
    SPINNER = enum.auto() # One for each ramp
    DROP_TARGET_SINGLE = enum.auto() # Drop targets are represented by 3 seperate switches
    ORBIT_ROLLOVER = enum.auto()
    MODE_QUALIFIER = enum.auto() # What is this again?

    HBFS_TYPE = enum.auto()
    REGULAR_TYPE = enum.auto()
    PYRAMID_TYPE = enum.auto()
    TRON_TYPE = enum.auto() # Another way to classify the ramp

# Define Game Event enumerations
class GameEvents(enum.Enum):

    # Don't change this
    def __new__(cls,*args, **kwds):
        #value = len(cls.__members__)+1
        value = args[0]
        obj = object.__new__(cls)
        obj._value_ = value
        return obj

    # Don't change this
    def __init__(self,init_event_mask,init_event_list):
        self.event_mask = init_event_mask
        self.types = init_event_list

    # This is where we define all the possible events within our game
    # Each event has an ID, switch mask, and list of event types

    # Don't change this group, these are the same accross all machines
    # Game Event         # Switch Mask    # Event type
    TIME_TICK =         None,           [EventTypes.TIME_TICK]
    LAUNCH_PUSH =       [8,0x01],       []
    LEFT_FLIPPER =      [8,0x02],       []
    RIGHT_FLIPPER =     [8,0x04],       []
    LEFT_STROKE =       [8,0x08],       [] # Stroke?
    RIGHT_STROKE =      [8,0x10],       []
    # I guess the pop bumper shots are going to be up here
    POP_LEFT =             [8,0x20],       [EventTypes.POP_BUMPER]
    POP_RIGHT =             [8,0x40],       [EventTypes.POP_BUMPER]

    # Game specific events. Don't delete
    START_PUSH =        [3,0x01],       [] 
    BALL_END =          [8,0x01],       []
    SELECT_PUSH =       [3,0x02],       []
    BALL_LAUNCH =       [3,0x04],       []
    BALL_DRAIN =        [3,0x40],       []

    
    # EXAMPLE EVENTS
    LEFT_ORBIT =        [4,0x01],     [EventTypes.MAIN_SHOT,EventTypes.MODE_QUALIFIER]    
    LEFT_RAMP_EXIT =    [4,0x02],     [EventTypes.MAIN_SHOT,EventTypes.TRON_TYPE,EventTypes.MODE_QUALIFIER]
    RIGHT_RAMP_EXIT =   [4,0x08],     [EventTypes.MAIN_SHOT,EventTypes.TRON_TYPE,EventTypes.MODE_QUALIFIER]
    RIGHT_ORBIT =       [4,0x10],     [EventTypes.MAIN_SHOT,EventTypes.MODE_QUALIFIER]
    CENTER_SPINNER =    [4,0x04],     [EventTypes.MAIN_SHOT,EventTypes.SPINNER,EventTypes.MODE_QUALIFIER]
    SCOOP_0 =           [4,0x20],     [EventTypes.MAIN_SHOT]\
    
    # TODO: Assign the correct masks and switches for each of our event
    # TODO: Pick the correct event types for each shot
    # DAFT PUNK PINBALL EVENTS
    HARDER_STANDUP =    [777, 0x01], [EventTypes.STANDUP_TARGET, EventTypes.HBFS_TYPE],
    BETTER_STANDUP =    [777, 0x02], [EventTypes.STANDUP_TARGET, EventTypes.HBFS_TYPE],
    FASTER_STANDUP =    [777, 0x03], [EventTypes.STANDUP_TARGET, EventTypes.HBFS_TYPE],
    STRONGER_STANDUP =  [777, 0x04], [EventTypes.STANDUP_TARGET, EventTypes.HBFS_TYPE],

    # IS THIS HOW IT WORKS?
    PYRAMID_SMASH =  [777, 0x05], [EventTypes.PYRAMID_TYPE, EventTypes.STANDUP_TARGET],
    DROP_TARGET_1 =  [777, 0x06], [EventTypes.PYRAMID_TYPE, EventTypes.DROP_TARGET_SINGLE],
    DROP_TARGET_2 =  [777, 0x07], [EventTypes.PYRAMID_TYPE, EventTypes.DROP_TARGET_SINGLE],
    DROP_TARGET_3 =  [777, 0x08], [EventTypes.PYRAMID_TYPE, EventTypes.DROP_TARGET_SINGLE],

    # Spinner signify the ramp shots (Maybe call them left and right ramp?)
    LEFT_RAMP_SPINNER =  [777, 0x09], [EventTypes.TRON_TYPE, EventTypes.SPINNER],
    RIGHT_RAMP_SPINNER =  [777, 0x10], [EventTypes.TRON_TYPE, EventTypes.SPINNER],
    REAR_ORBIT_SHOT =  [777, 0x11], [EventTypes.TRON_TYPE, EventTypes.ORBIT_ROLLOVER], # Shot representing hitting the rear rollover in the orbit

# These are the mappings between key presses on your keyboard and events.
# This allows you to simulate events on the keyboard without the physical pinball hardware.
# You can reassign this if you want to your particular events
Keyboard_Mapping_Dict = {
    pygame.K_t:     GameEvents.LEFT_STROKE,
    pygame.K_y:     GameEvents.RIGHT_STROKE,
    pygame.K_a:     GameEvents.SCOOP_0,
    pygame.K_s:     GameEvents.LEFT_ORBIT,
    pygame.K_d:     GameEvents.LEFT_RAMP_EXIT,
    pygame.K_f:     GameEvents.CENTER_SPINNER,
    pygame.K_g:     GameEvents.RIGHT_RAMP_EXIT,
    pygame.K_h:     GameEvents.RIGHT_ORBIT,

    pygame.K_LEFT:  GameEvents.LEFT_FLIPPER,
    pygame.K_RIGHT: GameEvents.RIGHT_FLIPPER,
    pygame.K_UP:    GameEvents.LAUNCH_PUSH,
    pygame.K_w:     GameEvents.BALL_LAUNCH,
    pygame.K_RETURN:  GameEvents.START_PUSH,
    pygame.K_BACKSPACE: GameEvents.BALL_DRAIN,
    pygame.K_SPACE: GameEvents.SELECT_PUSH,

    # KeyPresses for OUR SHOTS
    pygame.K_1: GameEvents.HARDER_STANDUP,
    pygame.K_2: GameEvents.BETTER_STANDUP,
    pygame.K_3: GameEvents.FASTER_STANDUP,
    pygame.K_4: GameEvents.STRONGER_STANDUP,

    pygame.K_5: GameEvents.POP_LEFT,
    pygame.K_6: GameEvents.POP_RIGHT,
    
    pygame.K_7: GameEvents.LEFT_RAMP_SPINNER,
    pygame.K_8: GameEvents.RIGHT_RAMP_SPINNER,
    pygame.K_9: GameEvents.REAR_ORBIT_SHOT,
    pygame.K_u: GameEvents.PYRAMID_SMASH,
    pygame.K_i: GameEvents.DROP_TARGET_1,
    pygame.K_o: GameEvents.DROP_TARGET_2,
    pygame.K_p: GameEvents.DROP_TARGET_3
}   

# This is the default scoring for particular shots when there isn't a special score implemented within your rules
# Updated according to (link below) Not yet in Millions's
# https://docs.google.com/document/d/18vOx3k68INuvZT0ngx1y79HDwag3ohA7pIhxVJZ9mpY/edit?tab=t.0# heading=h.vsb2clw4pagp
Default_Scoring_Dict = {
    GameEvents.TIME_TICK:       0,
    GameEvents.SCOOP_0:         100,
    GameEvents.LEFT_ORBIT:      100,
    GameEvents.LEFT_RAMP_EXIT:  100,
    GameEvents.CENTER_SPINNER:  100,
    GameEvents.RIGHT_RAMP_EXIT: 100,
    GameEvents.RIGHT_ORBIT:     100,
    GameEvents.LEFT_FLIPPER:    0,
    GameEvents.LEFT_STROKE:     0,
    GameEvents.RIGHT_FLIPPER:   0,
    GameEvents.RIGHT_STROKE:    0,

    # These happen all the time so when an event doesn't have a score it will give -999
    # That means ALL GAME EVENTS NEED A SCORE HERE (Maybe I can change it to 0 and only scoring ones give pts)
    GameEvents.HARDER_STANDUP: 5,
    GameEvents.BETTER_STANDUP: 5,
    GameEvents.FASTER_STANDUP: 5,
    GameEvents.STRONGER_STANDUP: 5,
    GameEvents.POP_LEFT: 2.5,
    GameEvents.POP_RIGHT: 2.5,
    GameEvents.PYRAMID_SMASH: 25,
    GameEvents.DROP_TARGET_1: 10,
    GameEvents.DROP_TARGET_2: 10,
    GameEvents.DROP_TARGET_3: 10,
    GameEvents.LEFT_RAMP_SPINNER: 40,
    GameEvents.RIGHT_RAMP_SPINNER: 70,
    GameEvents.REAR_ORBIT_SHOT: 55,
    GameEvents.BALL_DRAIN: 0,
    }
   
# Default Scoring for when an event/shot isn't part of the active mode
# This is basically just a class wrapper for the dictionary above
# DON'T CHANGE THIS
def basic_scoring(event: GameEvents, m_vars):
    return Default_Scoring_Dict.get(event,-999)

# We have some modes with special scoring, so we define their points here (based on the dict)
HBFS_Factor = 1 # Could be stackable / not go away so I may want to have ts here. IMPLEMENT LATER
def HBFS_Scoring(event: GameEvents, m_vars):
    # In this mode we have a multiplier
    if(EventTypes.HBFS_TYPE in event.types):
        return 3 * Default_Scoring_Dict.get(event,-999)
    return 1.5 * Default_Scoring_Dict.get(event,-999)


def Pyramid_Scoring(event: GameEvents, m_vars):
# In this mode we have a multiplier
    if(EventTypes.Pyramid_Scoring in event.types):
        return 1.5 * Default_Scoring_Dict.get(event,-999)
    return Default_Scoring_Dict.get(event,-999)

def Dual_Scoring(event: GameEvents, m_vars):
    score = Default_Scoring_Dict.get(event,-999)
    if(EventTypes.HBFS_TYPE in event.types):
            score =  3 * Default_Scoring_Dict.get(event,-999)
    if(EventTypes.Pyramid_Scoring in event.types):
            score =  1.5 * Default_Scoring_Dict.get(event,-999)
    return 2 * score




# This is a class containing the different background images you plan to use in your rules
# I may expand on this in the future, or really try to leverage the gifs. 
class BackgroundImages():
    MONOGRAM = pygame.transform.scale(pygame.image.load("./Background_Images/Monogram.png"),(1280,720))
    if(DEBUG_MODE):
        IDLE_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/greyBkg.png"),(1280,720))
        MAIN_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/greyBkg.png"),(1280,720))
        PYRAMID_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/greyBkg.png"),(1280,720))
    else:
        IDLE_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/IdleGif.gif"),(1280,720))
        MAIN_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/MainModeGif.gif"),(1280,720))
        PYRAMID_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/PyramidModeGif.gif"),(1280,720))
    
    FINAL_BKG = pygame.transform.scale(pygame.image.load("./Background_Images/RealPixelated.gif"),(1280,720))
    FINAL_BKG_SMALL = pygame.transform.scale(pygame.image.load("./Background_Images/SmallerPixelated.gif"),(1280,720))
    # Don't change this part
    def __init__(self) -> None:
        pass

# These are all of the different inserts you have on your playfield.
# You can change these and name them whatever you want
class Inserts(enum.Enum):
    LEFT_ORBIT = enum.auto()
    LEFT_RAMP = enum.auto()
    CENTER_SPINNER = enum.auto()
    RIGHT_RAMP = enum.auto()
    NEWTON = enum.auto()
    RIGHT_ORBIT = enum.auto()
    SCOOP = enum.auto()
    TEST_DRIVER = enum.auto()
    # THESE ARE SPECIFIC LIGHTS / Inserts. We should try to get a couple
    
# This function generates a dictionary of all the playfield inserts/indicators
# Each Insert/Indicator has four attributes that you will need to define
# Dictionary Key: This is the enumerator for the insert which you defined above in the Inserts class
# The other three attributes are passed to the Indicator initializer function
# Name: Name of the insert, this isn't really used within this version of the game engine, but you can still give it a name.
# Position: This a a list of x and y coordincates in inches: [x,y], which defines the location of the insert on the playfield.
#          These coordinates are used within some of LED animation functions. However, if you aren't using the premade animations,
#          you can just define the location as [0,0] or really any arbitrary position.
# Driver Mask: This defines which output of the I/O that insert is connected to. The first element of the list defines which bank,
#          and the second element defines which pin. The pin is defined as an 8-bit mask with a '1' in the postion corresponding
#          to desired output. For example, if you have an insert connected to the second pin of Bank 1, you would define the output 
#          mask as [1,0b00000010] if using binary representation or [1,0x02] if using hex representation. 
def GeneratePlayfieldIndicators():
    temp_dict = {
        Inserts.LEFT_ORBIT:     Indicator('Left Orbit',[7,0],[0,0x80]),
        Inserts.LEFT_RAMP:      Indicator('Left Shot',[6,0],[0,0x40]),
        Inserts.CENTER_SPINNER: Indicator('Center Spinner',[5,0],[0,0x20]),
        Inserts.NEWTON:         Indicator('Netwon',[4,0],[0,0x10]),
        Inserts.RIGHT_RAMP:     Indicator('Right Shot',[4,0],[0,0x08]),
        Inserts.RIGHT_ORBIT:    Indicator('Orbit',[4,0],[0,0x04]),
        Inserts.SCOOP:          Indicator('Scoop',[8,0],[1,0x01]),
        Inserts.TEST_DRIVER:     Indicator('Driver',[1,0],[3,0x40])
        # This allows us to use the lights (inserts) to indicate shots to take
    }
    return temp_dict



# Default Mode Display Function
# This function prints out mode state information to the output window
# DON'T CHANGE THIS
def default_mode_display(self):
    match self.display_detail:
        case 0:
            return 
        case 1:
            print(f"\tMode: {self.name}")
            return
        case 2:
            print(f"\tMode: {self.name}")
            temp_state = self.GetState()
            print(f"\t\t State: {temp_state.name}")
            vars_dict = vars(self.mode_vars)
            for var, value in vars_dict.items():
                print(f"\t\t", var, ": ", value)
            if len(self.alerts)>0:
                print(f"\t\t Alerts:")
                for alerts in self.alerts:
                    print(f"\t\t  {alerts}")
            return
        case 3:
            # print(f"\tMode: {self.name}")
            if len(self.alerts)>0:
                print(f"\tMode: {self.name}")
                print(f"\t\t Alerts:")
                for alerts in self.alerts:
                    print(f"\t\t  {alerts}")
            return

# Define Game Mode Class
# This defines the generic game mode class.
# DON'T CHANGE THIS
class GameMode:
    background_images = BackgroundImages()
    state_functions = {}
    display_handle = default_mode_display
    display_detail = 3
    alerts = []
    def __init__(self, init_name: str, init_state: str, func_handle: types.FunctionType, internal_variables):
        self.name = init_name
        self.current_state = init_state
        self.h_update = func_handle
        self.mode_vars = internal_variables
        
        # Start our music :)
        print("starting the song")
        pygame.mixer.music.load('EndOfLineRemix.mp3')
        pygame.mixer.music.play(-1)

    def PrintMode(self):
        self.display_handle()
    
    def AddStateFunction(self, func_name: str, func_handle: types.FunctionType):
        temp_name = func_name.upper()
        self.state_functions[temp_name] = func_handle

    def GetState(self)-> str:
        return self.current_state

    def SetState(self, set_state: str):
        self.current_state = set_state.upper()

    def UpdateState(self, event: GameEvents,screen):
        (score,animation,led_animation,background) = self.h_update(self, event,screen)
        return (score, animation,led_animation,background)


# Custom classes / enum / etc we will use for our modes. 
class HBFS(enum.Enum):
    NONE = 0
    HARDER = 1
    BETTER = 2
    FASTER = 3
    STRONGER = 4
    ACTIVATED = 5 # May use this for animation purposes and progress

# TODO: Figure out what the time tick actually is (fps)
HBSF_MODE_TIME_IN_MSEC = 45 * 10
PYRAMID_MODE_TIME_IN_MSEC = 25 * 10
HBSF_MODE_MULTIPLIER = 2
PYRAMID_MODE_MULTIPLIER = 2

# This is a wrapper function that creates a list of all your modes.
# Most of you will only need one mode (which may contain submodes), but hypothetically you
# can have multiple modes running in parallel.

# This is where we will create our modes / do most of the programming
# Each mode may have sub-modes. 

def GenerateModeList():
    # You must define three things for each mode
    # Mode States Enumerator: This is an enumerator class in which you define the states of the mode
    # Mode Variables Classes: This is a class containing any variables used within the mode
    # Mode State Transistion Function: This is a function that defines the state transistions between the states of the mode.
    # This is the heart of the rules and will include any scoring, graphics, sounds, and music calls as well.
    
    ##############################################################################################################
    # Mode States Enumerator
    ##############################################################################################################
    # Define States of Main Mode.
    # You can have submodes/substates that can be actived as well.
    class MainModeStates(enum.Enum):
        # This is the starting mode in which the player must with mode qualifier shots to qualify a mode
        QUALIFYING_MODES = enum.auto() 
        # Once enough qualifying shots are made, you move to the MODE_QUALIFIED state and awat for the player to hit the
        # Scoop shot
        MODE_QUALIFIED = enum.auto()
        # Once the scoop shot is made, the machine waits for you to select your mode
        MODE_SELECTION = enum.auto()
        # Mode A has three different stages you progress through
        MODE_A_0 = enum.auto()
        MODE_A_1 = enum.auto()
        MODE_A_2 = enum.auto()
        # Mode B is time based and has just one state
        MODE_B = enum.auto()

        ## DEFINE ALL OF OUR MODES HERE
        MAIN_DAFT_MODE = enum.auto() # This is the default state of the game

        # Our modes will all be tracked in the base state.
        # Once the base state recognises that a mode has been completed
        # It changes the state of the game into one of these

        # Start: Knock down all 3 drop targets next to the pyramid 
        # Rules: All pyramid shots are multiplied by 3 (25 * 3 per hit)
        # End: After 30 seconds, the drop shots respawn. (Time may vary)
        PYRAMID_MODE = enum.auto()

        # Start: Hitting the “Harder” target.
        # Rules: All HBFS targets’ points are multiplied by 1.5; if hit in order, then a small jackpot is awarded.
        # End: Timed / Ends after 1 minute.
        HBFS_MODE = enum.auto()

        # This seems less like a mode and more of like a keep track of ahh.
        # Start: (Edited since no more right ramp)
            # Hit the left ramp or rear Rollover 5 times
        # Rules: Extra life awarded.
        # End: Single event.
        TRON_MODE = enum.auto()

        # LARGE_JACKPOT = enum.auto() # These seem like events more than modes
        # SMALL_JACKPOT = enum.auto() # These seem like events more than modes

    ##############################################################################################################
    # Mode Variable Class
    ##############################################################################################################
    # This class contains any internal variables for that particular mode
    class main_modes_var:
        def __init__(self):
            self.qualifying_shot_count = 0 # This keeps track of how many mode qualifying shots have been made
            self.mode_selection_index = 0 # This keeps track of which mode the user has selected
            self.time_count = 0 # This keeps track of the time remaining within Mode B

            # Our variables for progress

            # Vars for HBFS Mode
            self.HBFS_progress = HBFS.NONE
            self.HBFS_time = 0
            # Var for tron progression
            self.tron_progress = 0
            # Vars to keep track of the pyramid mode
            self.drop_1_down = False
            self.drop_2_down = False
            self.drop_3_down = False
            self.Pyramid_time = 0
            # 3 Vars to keep track of the reunion mode
            self.reunionTron = False
            self.reunionPyramid = False
            self.reunionHBFS = False
            self.balls_left = 3 # Track how many lives player has

    ##############################################################################################################
    # Mode State Transition Function
    ##############################################################################################################
    # This contains the heart of the rules for your machine.
    # Essentially, we represent the rules as a gian state machine using the states defined above in the MainModeStates
    # enumerator and the events defined in the above GameEvents enumerator
    # This function will be called by the MachineClasses file (you don't need to worry about it), and will be passed an event.
    # You will then update your rules/state machine based on that event.
    # Within these rules, you will calculate/define four things
    # 1) score: This variable stores the score recieved for event
    # 2) animations: This is a list containing animation functions from the EventAnimations file. These functions draw graphics
    #               and text onto the display. You can append multiple animations/graphics to this list
    # 3) led_animations: This is a list containing LED/insert animation function from teh HonorsIndicator file. This animations
    #               turn on or off the inserts on your playfield. You can also use this to fire solenoids on your driver board
    
    def main_modes_st(self, event: GameEvents, screen):
        # initialize score variable to zero
        # this will get updated by the following code as needed
        score = 0 # Initialize score to zero, if your rules don't change it, it will return zero (which is okay)
        animations = [] # List of images used for animations
        led_animations = [] # List of LED/Insert Animations
        background = self.background_images.FINAL_BKG # Background image, your rules can change this
        self.alerts = [] # This is used for game engine debugging purposes (Don't set or change)

        # The machine converts a drain into BALL_END before updating the mode.
        if event in (GameEvents.BALL_DRAIN, GameEvents.BALL_END):
            self.mode_vars.balls_left = max(0, self.mode_vars.balls_left - 1)

        # update state machine and state transitions here
        # Case statement based on current mode state

        # Switch statement for figuring out which event occured

        match self.current_state:
            case MainModeStates.MAIN_DAFT_MODE:

                if event == GameEvents.TIME_TICK:

                    # Deplete mode timers (always doing this)
                    self.mode_vars.HBFS_time -= 1
                    self.mode_vars.Pyramid_time -= 1

                    import RenderGame
                    RenderGame.render(score = score)
                if event != GameEvents.TIME_TICK:
                    print("Main mode w/ event: " + event.name)

                # Reactivity based on what got hit
                if EventTypes.REGULAR_TYPE in event.types:
                    print("Regular Type Shot")

                
                if EventTypes.HBFS_TYPE in event.types:
                    print("Managing HBFS progress")
                    if(self.mode_vars.HBFS_progress == HBFS.NONE and event == GameEvents.HARDER_STANDUP):
                        self.mode_vars.HBFS_progress = HBFS.HARDER
                        print("None -> Harder")
                    elif(self.mode_vars.HBFS_progress == HBFS.HARDER and event == GameEvents.BETTER_STANDUP):
                        self.mode_vars.HBFS_progress = HBFS.BETTER
                        print("Harder -> Better")
                    elif(self.mode_vars.HBFS_progress == HBFS.BETTER and event == GameEvents.FASTER_STANDUP):
                        self.mode_vars.HBFS_progress = HBFS.FASTER
                        print("Better -> Faster")
                    elif(self.mode_vars.HBFS_progress == HBFS.FASTER and event == GameEvents.STRONGER_STANDUP):
                        self.mode_vars.HBFS_progress = HBFS.STRONGER
                        self.mode_vars.HBFS_progress = HBFS.NONE # Reset mode prog after reaching it
                        print("Faster -> Stronger")
                        print("Activated HBFS mode!")
                        
                        # They reached the goal!, advance to a mode and start the timer
                        self.mode_vars.HBFS_time = HBSF_MODE_TIME_IN_MSEC
                        self.mode_vars.HBFS_progress = HBFS.ACTIVATED
                    else:
                        print("HBFS progress reset")
                        self.mode_vars.HBFS_progress = HBFS.NONE
                        # If they get reset but hit harder -> Don't start at one
                        if(event == GameEvents.HARDER_STANDUP):
                            self.mode_vars.HBFS_progress = HBFS.HARDER

                if EventTypes.TRON_TYPE in event.types:
                    print("Managing Tron progress")
                    if(event == GameEvents.LEFT_RAMP_SPINNER 
                       or event == GameEvents.REAR_ORBIT_SHOT 
                       or event == GameEvents.RIGHT_RAMP_SPINNER):
                        self.mode_vars.tron_progress += 1

                    print("Tron prog:" + str(self.mode_vars.tron_progress))
                    if(self.mode_vars.tron_progress >= 5):
                        print("Tron Mode Complete: Extra Life!")
                        # Reward them
                        self.mode_vars.balls_left += 1
                        # Reset progress
                        self.mode_vars.tron_progress = 0

                                        
                if EventTypes.PYRAMID_TYPE in event.types:
                    if(event == GameEvents.DROP_TARGET_1):
                        self.mode_vars.drop_1_down = True
                    if(event == GameEvents.DROP_TARGET_2):
                        self.mode_vars.drop_2_down = True
                    if(event == GameEvents.DROP_TARGET_3):
                        self.mode_vars.drop_3_down = True
                    # Monitor their progress
                    if(self.mode_vars.drop_1_down 
                       and self.mode_vars.drop_2_down 
                       and self.mode_vars.drop_3_down):
                        print("Pyramid Mode Activated")
                        # TODO: Make the drop targets respawn (???)
                        print("")
                        self.mode_vars.drop_1_down = False
                        self.mode_vars.drop_1_down = False
                        self.mode_vars.drop_1_down = False
                        # Put them in pyramid mode
                        self.mode_vars.Pyramid_time = PYRAMID_MODE_TIME_IN_MSEC
                        # self.current_state = MainModeStates.PYRAMID_MODE

                # Since this is all in one mode, Going to do the socring logic here. 

                if(self.mode_vars.Pyramid_time > 0 and self.mode_vars.HBFS_time > 0):
                    score = Dual_Scoring(event,self.mode_vars)
                elif(self.mode_vars.Pyramid_time > 0): 
                    score = Pyramid_Scoring(event,self.mode_vars)
                elif(self.mode_vars.HBFS_time > 0):
                    score = HBFS_Scoring(event,self.mode_vars)
                else:
                    score = basic_scoring(event,self.mode_vars)











            case MainModeStates.PYRAMID_MODE:
                # Time progress and render I think
                if(self.mode_vars.Pyramid_time > 0
                   or event == GameEvents.BALL_DRAIN):
                    print('Pyramid mode over: ')
                    self.mode_vars.Pyramid_time = 0
                    self.current_state = MainModeStates.MAIN_DAFT_MODE

                # Run this modes timer
                if event != GameEvents.TIME_TICK:
                    self.mode_vars.Pyramid_time += 1
                if event != GameEvents.TIME_TICK:
                    print("Pyramid mode w/ event: " + event.name)

                score = Pyramid_Scoring(event,self.mode_vars)

            case MainModeStates.HBFS_MODE:
                # Check to see if mode is expired
                if(self.mode_vars.HBFS_time > 0 
                   or event == GameEvents.BALL_DRAIN):
                    print('HBFS mode over: ')
                    # Reset progress and go back to main mode
                    self.mode_vars.HBFS_progress = HBFS.NONE
                    self.current_state = MainModeStates.MAIN_DAFT_MODE

                if event != GameEvents.TIME_TICK:
                    print("HBFS mode w/ event: " + event.name)

                if event == GameEvents.TIME_TICK:
                    self.mode_vars.HBFS_time -= 1
                    print(str(self.mode_vars.HBFS_time))

                score = HBFS_Scoring(event,self.mode_vars)
            
            case MainModeStates.TRON_MODE:
                # I lowk dont think I even need a mode here but keeping it in for now
                self.mode_vars.balls_left += 1
                self.current_state = MainModeStates.MAIN_DAFT_MODE
                print("TRON_MODE")
            

            # EXAMPLE MODES (As development Progresses, these will become obsolete)

            # Currently qualifying a mode by making qualifying shots
            case MainModeStates.QUALIFYING_MODES:
                
                if event == GameEvents.TIME_TICK:
                    # These three line define a font, generate a text graphic using that font, then add the graphic animation to the list
                    
                    # TODO: get daft punk font.
                    mode_font = pygame.font.Font('DaftFont.ttf', 72)
                    mode_text = mode_font.render("SHOOT MAIN SHOTS", True, (255,255,255)) # Color represented by (0,0,0)
                    # append image_splash_hold animaiton to animations list. 
                    # Note that the duration is 1. This means it will only be shown for one frame, which is okay, because we redraw it every update 
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,300))))
                    # Turn on main shot inserts. Note duration is 1.
                    led_animations.append(SetIndicators('test',1,
                        [Inserts.LEFT_ORBIT,Inserts.LEFT_RAMP,Inserts.CENTER_SPINNER,Inserts.RIGHT_RAMP,Inserts.RIGHT_ORBIT],True,None))

                # Check if event is from a qualifying shot. Note we are checking the types list of the event.
                if EventTypes.MODE_QUALIFIER in event.types:
                    # Print debug output
                    print('Qualifying Shot')
                    # Create Shot Made text graphic and append to animation list
                    # Note this animation duration is 20 frames long.
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    mode_text = mode_font.render("SHOT MADE",True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(20,mode_text,mode_text.get_rect(center=(640,400))))
                    # Load and play sound effect for shot
                    shot_sound = pygame.mixer.Sound('blaster.wav')
                    shot_sound = pygame.mixer.Sound('blaster.wav')
                    shot_sound.set_volume(.3)
                    pygame.mixer.Sound.play(shot_sound)
                    # Increment qualifying shot count
                    self.mode_vars.qualifying_shot_count += 1
                    # Check if there is enough qualifying shots, then change state
                    if self.mode_vars.qualifying_shot_count >= 3:
                        self.current_state = MainModeStates.MODE_QUALIFIED
                        self.mode_vars.qualifying_shot_count = 0
                # This mode has no special scoring so just update score using the basic_scoring function
                score = basic_scoring(event,self.mode_vars)

            # Mode selection is qualified, waiting for scoop shot
            case MainModeStates.MODE_QUALIFIED:
                if event == GameEvents.TIME_TICK:
                    # Create text graphic
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    mode_text = mode_font.render("SHOOT THE SCOOP",True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,300))))
                    # Light up the Scoop insert and set to blinking
                    led_animations.append(SetIndicators('test',1,[Inserts.SCOOP],False,30))
                # Check if scoop shot
                if event == GameEvents.SCOOP_0:
                    # Update state to mode selection menu
                    self.current_state = MainModeStates.MODE_SELECTION
                    self.mode_vars.mode_selection_index = 0
                # Update score using basic scoring rules
                score = basic_scoring(event,self.mode_vars)
            # Mode scoop shot and currently selecting mode
            case MainModeStates.MODE_SELECTION:
                if event == GameEvents.TIME_TICK:
                    # Create "select your mode" text graphic
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    mode_text = mode_font.render("SELECT YOUR MODE",True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,300))))
                    # Update text indicating selected mode        
                    if self.mode_vars.mode_selection_index == 0:
                        led_animations.append(SetIndicators('test',1,[Inserts.LEFT_RAMP],True,None))
                        mode_font = pygame.font.Font('Guardians.ttf', 72)
                        mode_text = mode_font.render("MODE A",True, (255,255,255))
                        animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,400))))
                    elif self.mode_vars.mode_selection_index == 1:
                        led_animations.append(SetIndicators('test',1,[Inserts.RIGHT_RAMP],True,None))
                        mode_font = pygame.font.Font('Guardians.ttf', 72)
                        mode_text = mode_font.render("MODE B",True, (255,255,255))
                        animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,400))))


                # Check if right flipper button pressed
                if event == GameEvents.RIGHT_FLIPPER:
                    # Increment mode slection index
                    # Check for wrap around (this would be more interesting if we had more than two modes)
                    if self.mode_vars.mode_selection_index < 2:
                        self.mode_vars.mode_selection_index += 1
                    else:
                        self.mode_vars.mode_selection_index = 0
                if event == GameEvents.LEFT_FLIPPER:
                    # Decrement mode slection index
                    # Check for wrap around
                    if self.mode_vars.mode_selection_index > 0:
                        self.mode_vars.mode_selection_index -= 1
                    else:
                        self.mode_vars.mode_selection_index = 2
                

                # If start button is hit, activate selected mode
                if event == GameEvents.SELECT_PUSH:
                    # Add a sweeping animation for inserts
                    # led_animations.append(HorizontalSweep('Test Sweep',.3,None,1,-1.1))
                    # Kick ball out of scoop
                    led_animations.append(SetIndicators('Scoop Fire',1,[Inserts.TEST_DRIVER],True,None))
                    # Update state (for submodes) and change background music
                    if self.mode_vars.mode_selection_index == 0:
                        self.current_state = MainModeStates.MODE_A_0
                        pygame.mixer.music.load('Salvation Code.mp3')
                        # pygame.mixer.music.play(-1)
                    elif self.mode_vars.mode_selection_index == 1:
                        self.current_state = MainModeStates.MODE_B
                        self.mode_vars.time_count = 900 #900 frames = 30 seconds (900frames/(30frames/sec))
                        pygame.mixer.music.load('2517.mp3')
                        # pygame.mixer.music.play(-1)
                    else:
                        print("In unknown mode")


                # Calculate score using basic scoring
                score = basic_scoring(event,self.mode_vars)

            # The first step of the Mode A sequence of shots
            case MainModeStates.MODE_A_0:
                if event == GameEvents.TIME_TICK:
                    # Instruct which shot to make
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    mode_text = mode_font.render("SHOOT THE LEFT RAMP",True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,300))))
                # If that shot was made, award 1000 points and progress to next state
                if event == GameEvents.LEFT_RAMP_EXIT:
                    score = 1000
                    self.current_state = MainModeStates.MODE_A_1
                # If it was another shot, apply basic scoring
                else:
                    score = basic_scoring(event,self.mode_vars)
                # If the ball ends during this mode, end mode and go back to qualifying shots
                if event == GameEvents.BALL_END:
                    self.current_state = MainModeStates.QUALIFYING_MODES
            # The second shot of Mode A
            case MainModeStates.MODE_A_1:
                if event == GameEvents.TIME_TICK:
                    # Instruct player on which shot to make
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    mode_text = mode_font.render("SHOOT THE RIGHT RAMP",True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,300))))
                # If correct shot was made, award 1000 points
                if event == GameEvents.RIGHT_RAMP_EXIT:
                    score = 1000
                    self.current_state = MainModeStates.MODE_A_2
                else:
                    score = basic_scoring(event,self.mode_vars)
                # If ball ends, go back to qualifying shots
                if event == GameEvents.BALL_END:
                    self.current_state = MainModeStates.QUALIFYING_MODES
            # The third and final shot of Mode A
            case MainModeStates.MODE_A_2:
                if event == GameEvents.TIME_TICK:
                    # Instruct which shot to make
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    mode_text = mode_font.render("SHOOT CENTER SPINNER",True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,300))))
                # If shot made award points
                if event == GameEvents.CENTER_SPINNER:
                    score = 5000
                    # End mode and go back to qualifying modes
                    self.current_state = MainModeStates.QUALIFYING_MODES
                # Otherwise award basic scoring
                else:
                    score = basic_scoring(event,self.mode_vars)
                # If ball ends, end mode and go back to qualifying modes
                if event == GameEvents.BALL_END:
                    self.current_state = MainModeStates.QUALIFYING_MODES
            case MainModeStates.MODE_B:
                if event == GameEvents.TIME_TICK:
                    # Change background for this mode
                    background = self.background_images.BEARCAT
                    # Instruct player which shot to make
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    mode_text = mode_font.render("SHOOT CENTER SPINNER", True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,300))))
                    mode_font = pygame.font.Font('Guardians.ttf', 72)
                    # Show time remaining in this mode
                    mode_text = mode_font.render(f"COUNT DOWN {int(self.mode_vars.time_count/30)}",True, (255,255,255))
                    animations.append(EventAnimations.image_splash_hold(1,mode_text,mode_text.get_rect(center=(640,400))))                
                    self.mode_vars.time_count -= 1
                    # If out of time, reset back to qualifying modes.
                    if self.mode_vars.time_count <= 0:
                        self.current_state = MainModeStates.QUALIFYING_MODES
                # If spinner shot made, award points
                if event == GameEvents.CENTER_SPINNER:
                    score = 500
                # Otherwise use basic scoring
                else:
                    score = basic_scoring(event,self.mode_vars)
                # If ball ends, reset to qualifying modes
                if event == GameEvents.BALL_END:
                    self.current_state = MainModeStates.QUALIFYING_MODES

        
        import RenderGame
        RenderGame.set_balls_remaining(self.mode_vars.balls_left)
        if event == GameEvents.TIME_TICK:
            animations.append(RenderGame.HBFSAnimation(self.mode_vars))
            animations.append(RenderGame.TronAnimation(self.mode_vars))

        # Return results of event (After mode processing)
        return (score,animations,led_animations,background)

    # Create Main Mode using states, state transitions, and variables
    # main_mode = GameMode('Main Mode',MainModeStates.QUALIFYING_MODES,main_modes_st,main_modes_var()) # Start with example mode
    main_mode = GameMode('Main Mode' ,MainModeStates.MAIN_DAFT_MODE, main_modes_st,main_modes_var()) # Start with our mode

    # Create list of all modes (you will probably only have one)
    mode_list = [main_mode]
    # Return list of modes
    return mode_list
