from Coordinates import *
import numpy as np

class Element:
    def __init__(self, center: Coordinates, radius, parameters : dic, velocity : Coordinates = Coordinates(0,0),color : str = "black"):
        self.center        = center
        self.radius        = radius
        self.velocity      = velocity
        self.color         = color
        self.friction_coef = np.exp(-parameters["camp"]['coeficient_fregament'] * 1e-3)
    
    def show_element(self, stadium : Football_field):
        stadium.field.create_oval(self.center.x - self.radius, 
                                  self.center.y - self.radius,
                                  self.center.x + self.radius,
                                  self.center.y + self.radius,
                                  fill = self.color)

    def check_colision(self, elements_list : list):
        detected_colisions = []
        for other in elements_list:
            if (other is not self and 
                (self.center - other.center).lenght() < self.radius + other.radius):
                detected_colisions.append(other)
        return detected_colisions

    def colision(self, other : Coordinates):
        if hasattr(self, "possession") and hasattr(other, "team"):
            self.possession = other.team
        elif hasattr(other, "possession") and hasattr(self, "team"):
            other.possession = self.team
        delta          = other.center - self.center
        distance       = delta.lenght()
        normal         = delta.normalize()
        relative_speed = (other.velocity - self.velocity).dot(normal)
        if relative_speed < 0:
            correction     = normal * relative_speed * (2 / (1 + (self.radius/other.radius)**2))
            self.velocity  = self.velocity  + correction 
            other.velocity = other.velocity - correction
        self.velocity = self.velocity * self.friction_coef
        self.center   = self.center + self.velocity


    def step(self, stadium: Football_field):
        if (isinstance(stadium.anomalies, tuple) and 
            stadium.anomalies[0] == "foul"):
            return
        detected_colisions = self.check_colision(stadium.players_list + [stadium.ball])
        if detected_colisions:
            if stadium.anomalies == None and stadium.active_player != None:
                actor = stadium.active_player
                if stadium.ball in detected_colisions:
                    detected_colisions.remove(stadium.ball)
                    detected_colisions.insert(0, stadium.ball)
                for other in detected_colisions:
                    if (self == actor or other == actor):
                        if self == actor:
                            collided = other
                        else: 
                            collided = self
                        if collided == stadium.ball:
                            stadium.active_player_touched_ball = True
                        elif (collided.team != actor.team 
                              and not stadium.active_player_touched_ball):
                            spot              = Coordinates((actor.center.x + collided.center.x) / 2,
                                                            (actor.center.y + collided.center.y) / 2)
                            stadium.anomalies = ("foul", actor, collided, spot)
                            return
                self.colision(other)
            return
        if self.velocity.lenght() < 1e-1:
            self.velocity = Coordinates(0, 0)
        next_center = self.center + self.velocity
        if not self.radius <= next_center.x <= stadium.field_dimensions.x - self.radius:
            self.velocity.x *= -1
        if not self.radius <= next_center.y <= stadium.field_dimensions.y - self.radius:
            self.velocity.y *= -1
        self.velocity = self.velocity * self.friction_coef
        self.center   = self.center + self.velocity

    def check_foul_collision(self, other, stadium):
        actor = stadium.active_player
        if actor is None or (self is not actor and other is not actor):
            return False
        collided = other if self is actor else self
        if collided is stadium.ball:
            stadium.active_player_touched_ball = True
            return False
        if (
            hasattr(collided, "team")
            and collided.team != actor.team
            and not stadium.active_player_touched_ball
        ):
            spot = Coordinates(
                (actor.center.x + collided.center.x) / 2,
                (actor.center.y + collided.center.y) / 2,
            )
            stadium.anomalies = ("foul", actor, collided, spot)
            return True
        return False
