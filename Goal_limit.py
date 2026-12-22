from Limited_zone import *

class Goal_limit(Limited_zone):
    def __init__(self, bottom_left : Coordinates, top_right : Coordinates):
        super().__init__(bottom_left, top_right)

    def draw_goal(self, screen : Screen, stadium : Football_field):
        bottom_left_screen = screen.from_field_to_screen(self.bottom_left)
        top_right_screen = screen.from_field_to_screen(self.top_right)
        screen.display.create_rectangle(bottom_left_screen.x,
                                        bottom_left_screen.y,
                                        top_right_screen.x,
                                        top_right_screen.y,
                                        outline = "white",
                                        fill    = "#CCCCCC",
                                        width   = stadium.line_width * screen.zoom_scale)
