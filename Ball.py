import numpy as np
from Element import *
from Player import *
from Team import *
from Coordinates import *

class Ball(Element):
    def __init__(self, center, parameters : dic, velocity : Coordinates = Coordinates(0,0), color = "black", possession : str = "Up"):
        super().__init__(center, parameters["radi_pilota"], parameters = parameters, velocity = velocity, color = color)
        self.possession = possession
    def get_closest_player(self, team : Team):
        return team.get_closest_player(self.center)
