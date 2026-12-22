from Coordinates import *
from Player import *
from Goalkeeper import *
from Ball import *
from Team import *
from Field_limit import *
from Area_limit import *
from Goal_limit import *
import numpy as np
import tkinter as tk 
import time
import json

class Football_field:
    def __init__(self, parameters_file : str = "parameters", steady_state = True, selected_player = None, color : str = "#4C9A2A"):
        with open(parameters_file + '.json', encoding="utf-8") as file:
            parameters = json.load(file)
        self.parameters        = parameters
        self.field_dimensions  = Coordinates(parameters["camp"]['amplada'],
                                             parameters["camp"]['alçada'])
        self.team_up           = Team(self.field_dimensions, self.parameters, team = "Up", color = parameters["equips"]['colors'][0])
        self.team_down         = Team(self.field_dimensions, self.parameters, team = "Down", color = parameters["equips"]['colors'][1])
        self.team_turn         = self.team_down
        self.steady_state      = steady_state
        self.selected_player   = selected_player
        self.players_list      = self.team_up.team_list + self.team_down.team_list
        self.ball              = Ball(Coordinates(self.field_dimensions.x * 0.5, self.field_dimensions.y * 0.5), parameters = parameters)
        self.color             = color
        self.anomalies         = None
        self.line_width        = self.field_dimensions.lenght() * 5e-3
        self.field_limit       = Field_limit(self.field_dimensions * 0.1, self.field_dimensions * 0.9)
        self.upper_area        = Area_limit(Coordinates((self.field_dimensions.x - parameters["area_gran"]["amplada"]) * 0.5, self.field_dimensions.y * 0.1), Coordinates((self.field_dimensions.x + parameters["area_gran"]["amplada"]) * 0.5, self.field_dimensions.y * 0.1 + parameters["area_gran"]["alçada"]))
        self.upper_goal        = Goal_limit(Coordinates((self.field_dimensions.x - parameters["porteria"]["amplada"]) * 0.5, self.field_dimensions.y * 0.1 - parameters["porteria"]["alçada"]), Coordinates((self.field_dimensions.x + parameters["porteria"]["amplada"]) * 0.5, self.field_dimensions.y * 0.1))
        self.lower_area        = Area_limit(Coordinates((self.field_dimensions.x - parameters["area_gran"]["amplada"]) * 0.5, self.field_dimensions.y * 0.9 - parameters["area_gran"]["alçada"]), Coordinates((self.field_dimensions.x + parameters["area_gran"]["amplada"]) * 0.5, self.field_dimensions.y * 0.9))
        self.lower_goal        = Goal_limit(Coordinates((self.field_dimensions.x - parameters["porteria"]["amplada"]) * 0.5, self.field_dimensions.y * 0.9 + parameters["porteria"]["alçada"]), Coordinates((self.field_dimensions.x + parameters["porteria"]["amplada"]) * 0.5, self.field_dimensions.y * 0.9))
        self.active_player              = None
        self.active_player_touched_ball = False
        self.moving_goalkeeper          = bool(parameters["porter_mòbil"])
        self.selected_power             = 5
        self.complexity                 = parameters["nivell_de_dificultat"]

    def check_steady_state(self):
        for i in self.players_list + [self.ball]:
            if i.velocity.lenght() > 1e-1:
                return 
        self.steady_state = True

    def select_player(self, event):
        if not self.steady_state:
            return
        self.selected_player = None
        for player in self.team_turn.team_list:
            number = player.number_if_clicked(event)
            player.arrow_angle = player.get_angle_ball(self.ball)
            if number is not None:
                self.selected_player = number
                break

    def select_power(self, power):
        if self.selected_player is not None and 1 <= power <= 9:
            self.selected_power = power

    def select_direction(self, event):
        for player in self.team_turn.team_list:
            if player.number == self.selected_player:
                angle_step = np.pi / 100
                if event.keysym == "Left":
                    player.arrow_angle -= angle_step
                elif event.keysym == "Right":
                    player.arrow_angle += angle_step
                break

    def move_player(self, event):
        for player in self.team_turn.team_list:
            if player.number == self.selected_player:
                self.selected_player = None
                self.steady_state    = False
                if self.team_turn == self.team_up:
                    self.team_turn = self.team_down
                elif self.team_turn == self.team_down:
                    self.team_turn = self.team_up
                else:
                    print("ERROR")
                player.velocity      = Coordinates(np.cos(player.arrow_angle), np.sin(player.arrow_angle)) * self.selected_power
                self.active_player              = player
                self.active_player_touched_ball = False
    
    def engine_move(self):
        if self.team_turn is not self.team_up:
            return
        players     = [player for player in self.team_up.team_list if not isinstance(player, Goalkeeper)]
        goal    = Coordinates((self.lower_goal.bottom_left.x + self.lower_goal.top_right.x) / 2,
                           self.field_limit.top_right.y)
        attack  = (goal - self.ball.center).normalize()
        contact = self.ball.center - attack * ((self.ball.radius + players[0].radius) * 0.8)
        behind  = [player for player in players if (player.center - self.ball.center).dot(attack) < 0]
        if behind:
            players = behind
        players.sort(key=lambda player: (player.center - contact).lenght())
        choices = 1 + (9 - self.complexity) * (len(players) - 1) // 8
        player  = players[np.random.randint(choices)]
        angle   = np.arctan2(contact.y - player.center.y, contact.x - player.center.x)
        error   = (9 - self.complexity) * np.pi / 90
        angle  += np.random.uniform(-error, error)
        power   = 5 + (self.complexity - 1) // 2

        player.arrow_angle              = angle
        player.velocity                 = Coordinates(np.cos(angle), np.sin(angle)) * power
        self.selected_player            = None
        self.active_player              = player
        self.active_player_touched_ball = False
        self.team_turn                  = self.team_down
        self.steady_state               = False

    def show_field(self, screen : Screen):
        self.field_limit.draw_field_lines(screen, self)
        self.upper_area.draw_area(screen, self, mode = "Up")
        self.upper_goal.draw_goal(screen, self)
        self.lower_area.draw_area(screen, self, mode = "Down")
        self.lower_goal.draw_goal(screen, self)

    def check_anomalies(self):
        if self.anomalies is not None:
            return
        if (not self.field_limit.is_the_ball_in(self.ball) and 
            self.upper_goal.is_the_ball_in(self.ball) and 
            self.anomalies == None):
            self.anomalies = "Goal_down"
            return
        if (not self.field_limit.is_the_ball_in(self.ball) and 
            self.lower_goal.is_the_ball_in(self.ball) and 
            self.anomalies == None):
            self.anomalies = "Goal_up"
            return
        if (not self.field_limit.is_the_ball_in(self.ball)) and (self.anomalies == None):
            self.anomalies = ("out", self.ball.possession, self.ball.center)
            return

    def out(self, screen : Screen):
        for element in self.players_list + [self.ball]:
            element.velocity = Coordinates(0, 0)

        _, ball_out_possession,ball_out_position = self.anomalies 
        ball_out_location   = None
        # Out right
        if ball_out_position.x > self.field_limit.top_right.x:
            ball_out_position.x = self.field_limit.top_right.x
            ball_out_location   = "Right"
            screen.show_announcement("OUT")
        # Out left
        elif ball_out_position.x < self.field_limit.bottom_left.x:
            ball_out_position.x = self.field_limit.bottom_left.x
            ball_out_location   = "Left"
            screen.show_announcement("OUT")
        # Corner up right
        elif ((ball_out_position.y < self.field_limit.bottom_left.y) and 
              (ball_out_possession == "Up") and 
              (self.field_limit.top_right.x >= ball_out_position.x >= self.upper_goal.top_right.x)):
            ball_out_position.x = self.field_limit.top_right.x
            ball_out_position.y = self.field_limit.bottom_left.y
            ball_out_location   = "Right"
            screen.show_announcement("CORNER")
        # Corner up left
        elif ((ball_out_position.y < self.field_limit.bottom_left.y) and 
              (ball_out_possession == "Up") and 
              (self.field_limit.bottom_left.x <= ball_out_position.x <= self.upper_goal.bottom_left.x)):
            ball_out_position.x = self.field_limit.bottom_left.x
            ball_out_position.y = self.field_limit.bottom_left.y
            ball_out_location   = "Left"
            screen.show_announcement("CORNER")
        # Up goal 
        elif ((ball_out_position.y < self.field_limit.bottom_left.y) and 
              (ball_out_possession == "Down") and 
              ((self.field_limit.bottom_left.x <= ball_out_position.x <= self.upper_goal.bottom_left.x) or 
              (self.field_limit.top_right.x >= ball_out_position.x >= self.upper_goal.top_right.x))):
            ball_out_position   = self.upper_area.penalty_point
            ball_out_location   = "Top"
            screen.show_announcement("GOAL KICK")
        # Corner down right
        elif ((ball_out_position.y > self.field_limit.top_right.y) and 
              (ball_out_possession == "Down") and 
              (self.field_limit.top_right.x >= ball_out_position.x >= self.upper_goal.top_right.x)):
            ball_out_position.x = self.field_limit.top_right.x
            ball_out_position.y = self.field_limit.top_right.y
            ball_out_location   = "Right"
            screen.show_announcement("CORNER")
        # Corner up left
        elif ((ball_out_position.y > self.field_limit.top_right.y) and 
              (ball_out_possession == "Down") and 
              (self.field_limit.bottom_left.x <= ball_out_position.x <= self.upper_goal.bottom_left.x)):
            ball_out_position.x = self.field_limit.bottom_left.x
            ball_out_position.y = self.field_limit.top_right.y
            ball_out_location   = "Left"
            screen.show_announcement("CORNER")
        # Down goal 
        elif ((ball_out_position.y > self.field_limit.top_right.y) and 
              (ball_out_possession == "Up") and 
              ((self.field_limit.bottom_left.x <= ball_out_position.x <= self.upper_goal.bottom_left.x) or 
              (self.field_limit.top_right.x >= ball_out_position.x >= self.upper_goal.top_right.x))):
            ball_out_position   = self.lower_area.penalty_point
            ball_out_location   = "Bottom"
            screen.show_announcement("GOAL KICK")
        else:
            raise ValueError("Fake 'out' trigger")
        self.ball.center = ball_out_position
        if ball_out_possession == "Up":
            closest_player = self.ball.get_closest_player(self.team_down)
        elif ball_out_possession == "Down":
            closest_player = self.ball.get_closest_player(self.team_up)
        else:
            raise ValueError("The aviable values for ball.possession are 'Up' and 'Down'.\n")
        offset = self.ball.radius + closest_player.radius + (min([self.field_limit.bottom_left.x, self.field_dimensions.x - self.field_limit.top_right.x]) * 0.2)
        if ball_out_location == "Right":
            closest_player.center = Coordinates(self.ball.center.x + offset , self.ball.center.y)
        if ball_out_location == "Left":
            closest_player.center = Coordinates(self.ball.center.x - offset , self.ball.center.y)
        if ball_out_location == "Top":
            closest_player.center = Coordinates(self.ball.center.x, self.ball.center.y - offset)
        if ball_out_location == "Bottom":
            closest_player.center = Coordinates(self.ball.center.x, self.ball.center.y + offset)
        if closest_player.team == "Up":
            self.team_turn = self.team_up
        elif closest_player.team == "Down":
            self.team_turn = self.team_down
        self.anomalies = None

    def goal(self, team : str, screen : Screen):
        screen.show_announcement("GOAL")
        if team == "Up":
            self.team_up.score += 1 
            scoring_team = self.team_up
            self.team_turn      = self.team_down
        elif team == "Down":
            self.team_down.score += 1 
            scoring_team = self.team_down
            self.team_turn        = self.team_up
        for element in self.players_list + [self.ball]:
            element.velocity = Coordinates(0,0)
        self.team_up.set_players_to_starting_position(self.field_dimensions)
        self.team_down.set_players_to_starting_position(self.field_dimensions)
        self.steady_state = True 
        self.anomalies    = None
        self.ball.center  = Coordinates((self.field_limit.top_right.x + self.field_limit.bottom_left.x) / 2, (self.field_limit.top_right.y + self.field_limit.bottom_left.y) / 2)


    def foul(self, screen : Screen):
        _, fouler, fouled_player, spot = self.anomalies
        for element in self.players_list + [self.ball]:
            element.velocity = Coordinates(0, 0)
        if isinstance(fouled_player, Goalkeeper):
            if fouled_player.team == "Up":
                fouled_player = self.team_up.get_closest_player(fouled_player.center)
            if fouled_player.team == "Down":
                fouled_player = self.team_down.get_closest_player(fouled_player.center)
            fouled_player.center = spot
        penalty_area = None
        goal         = None

        if fouler.team == "Up" and self.upper_area.is_coordinate_in(spot):
            penalty_area         = self.upper_area
            goal                 = self.upper_goal
            defending_team       = self.team_up
            goal_keeper_position = Coordinates((self.field_limit.top_right.x + self.field_limit.bottom_left.x) / 2, self.field_limit.bottom_left.y)
        elif fouler.team == "Down" and self.lower_area.is_coordinate_in(spot):
            penalty_area         = self.lower_area
            goal                 = self.lower_goal
            defending_team       = self.team_down
            goal_keeper_position = Coordinates((self.field_limit.top_right.x + self.field_limit.bottom_left.x) / 2, self.field_limit.top_right.y)

        if penalty_area is not None:
            screen.show_announcement("PENALTY")
            spot              = penalty_area.penalty_point
            self.ball.center  = spot
            goalkeeper        = defending_team.get_goalkeeper()
            away_from_goal    = (spot - goal_keeper_position).normalize()
            fouled_player.center = spot + away_from_goal * (self.ball.radius + fouled_player.radius * 2)
            others            = [player for player in self.players_list if player is not fouled_player and not isinstance(player, Goalkeeper)]
            for i, player in enumerate(others, start=1):
                player.center = Coordinates(self.field_dimensions.x * i / (len(others) + 1), (self.field_limit.top_right.y + self.field_limit.bottom_left.y) / 2)
        else:
            screen.show_announcement("FOUL")
            self.ball.center = spot
            for player in self.players_list:
                if player.team == fouler.team or player is fouled_player:
                    away      = player.center - spot
                    if player.team == fouler.team:
                        clearance = self.ball.radius + 10 * player.radius
                    else:
                        clearance = self.ball.radius + 2 * player.radius
                    if away.lenght() < clearance:
                        target = spot + away.normalize() * clearance
                        player.center = Coordinates(max(self.field_limit.bottom_left.x + player.radius, 
                                                        min(self.field_limit.top_right.x - player.radius, target.x)),
                                                    max(self.field_limit.bottom_left.y + player.radius,
                                                        min(self.field_limit.top_right.y - player.radius, target.y)))
        self.ball.possession = fouled_player.team
        if fouled_player.team == "Up":
            self.team_turn = self.team_up 
        elif fouled_player.team == "Down":
            self.team_turn = self.team_down
        self.selected_player            = None
        self.active_player              = None
        self.active_player_touched_ball = False
        self.steady_state               = True
        self.anomalies                  = None
