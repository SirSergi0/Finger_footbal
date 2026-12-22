from Player import *
from Coordinates import *

class Goalkeeper(Player):
    def __init__(self, center, number : int, parameters : dic, velocity : Coordinates = Coordinates(0,0), color = "black", team = None):
        super().__init__(center, number, parameters, velocity = Coordinates(0,0), color = color, team = team)
        self.goalkeeper_direction = 1
 
    def step(self, stadium: Football_field):
        self.velocity = Coordinates(0, 0)
        if stadium.moving_goalkeeper == True:
            goal   = stadium.upper_goal if self.team == "Up" else stadium.lower_goal
            left   = goal.bottom_left.x + self.radius
            right  = goal.top_right.x - self.radius
            next_x = self.center.x + self.goalkeeper_direction * 3
            if next_x <= left:
                self.center.x = left
                self.goalkeeper_direction = 1
            elif next_x >= right:
                self.center.x = right
                self.goalkeeper_direction = -1
            else:
                self.center.x = next_x
        return

    def number_if_clicked(self, event):
        if isinstance(self,Goalkeeper):
            return None

