from Limited_zone import *

class Area_limit(Limited_zone):
    def __init__(self, bottom_left : Coordinates, top_right : Coordinates):
        super().__init__(bottom_left, top_right)
    
    def draw_area(self, screen : Screen, stadium : Football_field, mode : str):
        self.show(screen, stadium)
        # minor area
        if mode == "Up":
            q_1 = screen.from_field_to_screen(Coordinates((stadium.field_dimensions.x - stadium.parameters["area_petita"]["amplada"] ) * 0.5,  stadium.field_dimensions.y * 0.9))
            q_2 = screen.from_field_to_screen(Coordinates((stadium.parameters["area_petita"]["amplada"] + stadium.field_dimensions.x) * 0.5,  stadium.field_dimensions.y * 0.9 - stadium.parameters["area_petita"]["alçada"]))
        elif mode == "Down":
            q_1 = screen.from_field_to_screen(Coordinates((stadium.field_dimensions.x - stadium.parameters["area_petita"]["amplada"]) * 0.5,  stadium.field_dimensions.y * 0.1))
            q_2 = screen.from_field_to_screen(Coordinates((stadium.parameters["area_petita"]["amplada"] + stadium.field_dimensions.x) * 0.5,  stadium.field_dimensions.y * 0.1 + stadium.parameters["area_petita"]["alçada"]))

        screen.display.create_rectangle(q_1.x,
                                        q_1.y,
                                        q_2.x,
                                        q_2.y,
                                        width = stadium.line_width * screen.zoom_scale)
        # penalty point
        if mode == "Up":
            y_1 = 0.25
        elif mode == "Down":
            y_1 = 0.75

        self.penalty_point = self.from_zone_to_field(Coordinates(0.5, y_1))
        q_1    = screen.from_field_to_screen(self.penalty_point)
        radius = (self.top_right.x - self.bottom_left.x) * 0.01 * screen.zoom_scale
        screen.display.create_oval(q_1.x - radius,
                                   q_1.y - radius,
                                   q_1.x + radius,
                                   q_1.y + radius,
                                   fill  = "white",
                                   width = stadium.line_width * screen.zoom_scale)

        if mode == "Up":
            starting_angle = 200
            y_1            = 0.2
        elif mode == "Down":
            starting_angle = 20 
            y_1            = 0.8
        else:
            raise ValueError("The only aviable modes are 'Up' and 'Down'.")
        
        q_1    = screen.from_field_to_screen(self.from_zone_to_field(Coordinates(0.5, y_1)))
        radius = (self.top_right.x - self.bottom_left.x) * 0.35 * screen.zoom_scale
        screen.display.create_arc(q_1.x - radius,
                                  q_1.y - radius,
                                  q_1.x + radius,
                                  q_1.y + radius,
                                  start   = starting_angle,
                                  extent  = 140,
                                  style   = tk.ARC,
                                  outline = "white",
                                  width   = stadium.line_width * screen.zoom_scale)
