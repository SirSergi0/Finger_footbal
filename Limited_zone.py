from Screen import *
from Football_field import * 
from Ball import * 

class Limited_zone:
    def __init__(self, bottom_left : Coordinates, top_right : Coordinates):
        self.bottom_left = bottom_left
        self.top_right = top_right

    def show(self, screen : Screen, stadium : Football_field):
        bottom_left_screen = screen.from_field_to_screen(self.bottom_left)
        top_right_screen   = screen.from_field_to_screen(self.top_right)
        screen.display.create_rectangle(bottom_left_screen.x,
                                        bottom_left_screen.y,
                                        top_right_screen.x,
                                        top_right_screen.y,
                                        outline = "white",
                                        width   = stadium.line_width * screen.zoom_scale)

    def from_zone_to_field(self, zone_point : Coordinates):
        return Coordinates(self.bottom_left.x + zone_point.x * (self.top_right.x - self.bottom_left.x), 
                           self.top_right.y + zone_point.y * (self.bottom_left.y - self.top_right.y))

    def is_coordinate_in(self, cord : Coordinates):
        return ((self.bottom_left.x <= cord.x <= self.top_right.x) and 
                (self.bottom_left.y <= cord.y <= self.top_right.y))

    def is_the_ball_in(self, ball : Ball):
        return self.is_coordinate_in(ball.center)
