from Coordinates import *
from Element import *
import numpy as np
import tkinter as tk 

class Player(Element):
    def __init__(self, center, number : int, parameters : dic, velocity : Coordinates = Coordinates(0,0), color = "black", team = None):
        super().__init__(center, parameters["equips"]['radi_jugador'], parameters = parameters, velocity = velocity, color = color)
        self.number        = number
        self.team          = team
        self.arrow_angle   = 0
    
    def show_arrow(self, stadium : Football_field):
        stadium.field.create_line(self.center.x,
                                  self.center.y, 
                                  self.center.x + 2 * self.radius * np.cos(self.arrow_angle), 
                                  self.center.y + 2 * self.radius * np.sin(self.arrow_angle),
                                  width = self.radius / 6,
                                  fill  = self.color,
                                  arrow = tk.LAST)

    def show_player(self, stadium : Football_fied):
        if (stadium.selected_player == self.number and self in stadium.team_turn.team_list):
            self.show_arrow(stadium)
        self.show_element(stadium)
        stadium.field.create_text(self.center.x,
                                  self.center.y,
                                  text = str(self.number),
                                  fill = "white",
                                  font = ("NovaMono for Powerline", int(self.radius / 1.5), "bold"))
    
    def number_if_clicked(self, event):
        if (Coordinates(event.x, event.y) - self.center).lenght() < self.radius:
            return self.number

    def get_angle_ball(self, ball):
        delta = ball.center - self.center
        return np.arctan2(delta.y, delta.x)
