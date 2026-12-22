import time
from Coordinates import *
from Goalkeeper import *
from Element import *
from Football_field import *
from Player import *
from Ball import *
from Screen import *

stadium = Football_field()
screen  = Screen(stadium)
screen.show_menu()

while True:
    screen.play(stadium)
    time.sleep(20e-3)
