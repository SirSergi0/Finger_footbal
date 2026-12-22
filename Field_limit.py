from Limited_zone import *

class Field_limit(Limited_zone):
    def __init__(self, bottom_left : Coordinates, top_right : Coordinates):
        super().__init__(bottom_left, top_right)

    def draw_field_lines(self, screen : Screen, stadium : Football_field):
        self.show(screen, stadium)
        # division_line
        q_1 = screen.from_field_to_screen(self.from_zone_to_field(Coordinates(0, 0.5)))
        q_2 = screen.from_field_to_screen(self.from_zone_to_field(Coordinates(1, 0.5)))
        screen.display.create_line(q_1.x,
                                   q_1.y,
                                   q_2.x,
                                   q_2.y,
                                   fill  = "white",
                                   width = stadium.line_width * screen.zoom_scale)
        # Central circle
        q_1    = screen.from_field_to_screen(self.from_zone_to_field(Coordinates(0.5, 0.5)))
        radius = stadium.parameters["radi_centre"] * screen.zoom_scale
        screen.display.create_oval(q_1.x - radius,
                                   q_1.y - radius,
                                   q_1.x + radius,
                                   q_1.y + radius,
                                   width = stadium.line_width * screen.zoom_scale)
        radius = (self.top_right.x - self.bottom_left.x) * 0.01 * screen.zoom_scale
        screen.display.create_oval(q_1.x - radius,
                                   q_1.y - radius,
                                   q_1.x + radius,
                                   q_1.y + radius,
                                   fill  = "white",
                                   width = stadium.line_width * screen.zoom_scale)

        # corners semicircles
        corners = [
            (screen.from_field_to_screen(self.from_zone_to_field(Coordinates(0, 0))), 0),
            (screen.from_field_to_screen(self.from_zone_to_field(Coordinates(1, 0))), 90),
            (screen.from_field_to_screen(self.from_zone_to_field(Coordinates(0, 1))), 270),
            (screen.from_field_to_screen(self.from_zone_to_field(Coordinates(1, 1))), 180)
        ]
        radius  =  (self.top_right.x - self.bottom_left.x) * 0.05 * screen.zoom_scale
        for corner, start_angle in corners:
            screen.display.create_arc(corner.x - radius,
                                      corner.y - radius,
                                      corner.x + radius,
                                      corner.y + radius,
                                      start   = start_angle,
                                      extent  = 90,
                                      style   = tk.ARC,
                                      outline = "white",
                                      width   = stadium.line_width * screen.zoom_scale)
