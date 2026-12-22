import json
import tkinter as tk 
import time
from Coordinates import *
from Football_field import *
from Screen_coordinates import *
from Player import *

class Screen:
    def __init__(self, stadium : Football_field,  parameters_file : str = "parameters_2"):
        self.screen_dimensions = Coordinates(stadium.parameters["zoom"][0],
                                             stadium.parameters["zoom"][1])
        self.players_list = stadium.players_list
        self.ball         = stadium.ball
        self.zoom_scale   = 2 / 3
        self.view_center  = self.ball.center
        self.display      = tk.Canvas(tk.Tk(),
                                      width=self.screen_dimensions.x,
                                      height=self.screen_dimensions.y,
                                      bg="#8F5E2C")
        self.display.pack()
        self.display.bind("<Button-1>", lambda event: self.select_player(event, stadium))
        self.display.bind("<Left>",     stadium.select_direction)
        self.display.bind("<Right>",    stadium.select_direction)
        self.display.bind("<Return>",   stadium.move_player)
        for key in ("w", "a", "s", "d"):
            self.display.bind(f"<KeyPress-{key}>", self.pan_view)
        for number in range(1, 10):
            self.display.bind(f"<KeyPress-{number}>",
                              lambda event, number=number: self.handle_number_key(event, number, stadium))
        self.screen_state = "menu"
        self.game_mode    = "pvp"

    def pan_view(self, event):
        if self.screen_state != "play":
            return
        step       = 10 / self.zoom_scale
        directions = {"w": (0, -1),
                      "a": (-1, 0),
                      "s": (0, 1),
                      "d": (1, 0)}
        dx, dy = directions[event.keysym]
        self.view_center = Coordinates(self.view_center.x + dx * step,
                                       self.view_center.y + dy * step)

    def handle_number_key(self, event, number, stadium):
        if self.screen_state != "play":
            return
        if stadium.selected_player is not None:
            stadium.select_power(number)
        else:
            self.set_zoom(event, number)

    def set_zoom(self, event, number : int):
        if self.screen_state != "play":
            return
        self.zoom_scale = (number + 1) / 3

    def from_field_to_screen(self, field_point: Coordinates):
        screen_point = (self.screen_dimensions / 2  + (field_point - self.view_center) * self.zoom_scale)
        return Screen_coordinates(screen_point.x, screen_point.y)


    def from_screen_to_field(self, screen_point: Screen_coordinates):
        field_point = (self.view_center + (screen_point - self.screen_dimensions / 2) / self.zoom_scale)
        return Coordinates(field_point.x, field_point.y)

    def show_element(self, element : Element):
        if self.screen_state != "play":
            return
        element_coordinates = self.from_field_to_screen(element.center)
        element_radius      = element.radius * self.zoom_scale
        self.display.create_oval(element_coordinates.x - element_radius, 
                                 element_coordinates.y - element_radius,
                                 element_coordinates.x + element_radius,
                                 element_coordinates.y + element_radius,
                                 fill = element.color)

    def draw_stadium_limits(self, stadium : Football_field):
        if self.screen_state != "play":
            return
        field_dimensions_1 = self.from_field_to_screen(Coordinates(0,0))
        field_dimensions_2 = self.from_field_to_screen(stadium.field_dimensions)
        self.display.create_rectangle(field_dimensions_1.x,
                                      field_dimensions_1.y,
                                      field_dimensions_2.x,
                                      field_dimensions_2.y,
                                      outline = "black",
                                      fill    = "#4C9A2A")
        stadium.show_field(self)

    def select_player(self, event, stadium : Football_field):
        if self.screen_state != "play":
            return
        stadium.select_player(self.from_screen_to_field(Coordinates(event.x,event.y)))

    def show_player_arrow(self, player : Player, stadium : Football_field):
        if self.screen_state != "play":
            return
        player_center = self.from_field_to_screen(player.center)
        player_radius = player.radius * self.zoom_scale
        self.display.create_line(player_center.x,
                                 player_center.y, 
                                 player_center.x + 2 * player_radius * np.cos(player.arrow_angle), 
                                 player_center.y + 2 * player_radius * np.sin(player.arrow_angle),
                                 width = player_radius / 6,
                                 fill  = player.color,
                                 arrow = tk.LAST)

    def show_player(self, player : Player, stadium : Football_field):
        if self.screen_state != "play":
            return
        if (stadium.selected_player == player.number and player in stadium.team_turn.team_list):
            self.show_player_arrow(player, stadium)
        self.show_element(player)
        player_coordinates = self.from_field_to_screen(player.center)
        self.display.create_text(player_coordinates.x,
                                 player_coordinates.y,
                                 text = str(player.number),
                                 fill = "white",
                                 font = ("NovaMono for Powerline", int(player.radius * self.zoom_scale / 1.5), "bold"))
    def show_announcement(self, text : str):
        if self.screen_state != "play":
            return
        self.display.create_rectangle(self.screen_dimensions.x * 0.43,
                                      self.screen_dimensions.y * 0.15,
                                      self.screen_dimensions.x * 0.57,
                                      self.screen_dimensions.y * 0.20,
                                      fill    = "black",
                                      outline = "black")
        self.display.create_text(self.screen_dimensions.x * 0.5,
                                 self.screen_dimensions.y * 0.175,
                                 text = f"{text}",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 30, "bold"))
        self.display.update()
        time.sleep(3)
    
    def show_scoreboard(self, stadium : Football_field):
        if self.screen_state != "play":
            return
        self.display.create_rectangle(self.screen_dimensions.x * 0.43,
                                      self.screen_dimensions.y * 0.05,
                                      self.screen_dimensions.x * 0.57,
                                      self.screen_dimensions.y * 0.1,
                                      fill    = "black",
                                      outline = "black")
        self.display.create_text(self.screen_dimensions.x * 0.5,
                                 self.screen_dimensions.y * 0.075,
                                 text = f"{stadium.team_up.score} - {stadium.team_down.score}",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 30, "bold"))
        radius = self.screen_dimensions.x * 0.008
        center = Screen_coordinates(self.screen_dimensions.x * 0.45, self.screen_dimensions.y * 0.075)
        self.display.create_oval(center.x - radius,
                                 center.y - radius,
                                 center.x + radius,
                                 center.y + radius,
                                 fill = stadium.team_up.team_color)
        center = Screen_coordinates(self.screen_dimensions.x * 0.55, self.screen_dimensions.y * 0.075)
        self.display.create_oval(center.x - radius,
                                 center.y - radius,
                                 center.x + radius,
                                 center.y + radius,
                                 fill = stadium.team_down.team_color)

        self.display.create_rectangle(self.screen_dimensions.x * 0.80,
                                      self.screen_dimensions.y * 0.05,
                                      self.screen_dimensions.x * 0.94,
                                      self.screen_dimensions.y * 0.1,
                                      fill    = "black",
                                      outline = "black")
        self.display.create_text(self.screen_dimensions.x * 0.87,
                                 self.screen_dimensions.y * 0.075,
                                 text = f"Power : {stadium.selected_power}",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 30, "bold"))



    def add_button(self, text, display_hight, command):
        button = tk.Button(self.display,
                           text    = text, 
                           font    = ("NovaMono for Powerline", 15, "bold"),
                           command = command)
        self.display.create_window(self.screen_dimensions.x / 2,
                                   display_hight,
                                   window = button,
                                   width  = self.screen_dimensions.x * 0.1,
                                   height = self.screen_dimensions.y * 0.05)

    def show_menu(self):
        self.screen_state = "menu"
        self.display.delete("all")
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.28,
                                 text = "FINGER FOOTBALL",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 32, "bold"))

        self.add_button("Play",     self.screen_dimensions.y * 0.48, self.show_game_modes)
        self.add_button("Controls", self.screen_dimensions.y * 0.59, self.show_controls)
        self.add_button("Rules",    self.screen_dimensions.y * 0.70, self.show_rules)
    
    def show_game_modes(self):
        self.screen_state = "modes"
        self.display.delete("all")
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.30,
                                 text = "Choose Game Mode",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 32, "bold"))
        self.add_button("1 player", self.screen_dimensions.y * 0.46,
                        lambda: self.start_game("pve"))
        self.add_button("2 players", self.screen_dimensions.y * 0.57,
                        lambda: self.start_game("pvp"))
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.66,
                                 text = "Player vs Engine: you control the team in the bottom.",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 16))
        self.add_button("Back", self.screen_dimensions.y * 0.76, self.show_menu)

    def show_rules(self):
        self.screen_state = "rules"
        self.display.delete("all")
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.32,
                                 text = "Rules",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 32, "bold"))
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.50,
                                 text = "Score by sending the ball into the opposing team’s goal.\n"
                                 "Teams take turns making moves to gain possession and score.\n" "If the ball goes out of play, the opposing team gets the restart.\n"
                                 "A foul occurs when a player contacts an opponent before touching the ball.\n" 
                                 "Fouls inside the penalty area result in a penalty.\n"
                                 "The first team to score 3 goals wins.\n",
                                 fill    = "white",
                                 font    = ("NovaMono for Powerline", 20),
                                 justify = "center")
        self.add_button("Back", self.screen_dimensions.y * 0.75, self.show_menu)

    def start_game(self, game_mode ):
        self.game_mode    = game_mode
        self.screen_state = "play"
        self.display.delete("all")

    def show_controls(self):
        self.screen_state = "controls"
        self.display.delete("all")
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.32,
                                 text = "Controls",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 32, "bold"))
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.50,
                                 text = "Select player : click\n"
                                        "Aim           : Left-Right arrow\n"
                                        "Move          : Enter\n"
                                        "Power         : 1-9 after selecting a player\n"
                                        "Zoom          : 1-9 with no player selected\n"
                                        "Move camera   : w-a-s-d",
                                 fill = "white",
                                 font = ("NovaMono for Powerline", 20))
        self.add_button("Back", self.screen_dimensions.y * 0.75, self.show_menu)

    def show_winner(self, winning_team, stadium: Football_field):
        self.screen_state = "winner"
        self.display.delete("all")
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.30,
                                 text    = "GAME OVER",
                                 fill    = "white",
                                 font    = ("NovaMono for Powerline", 32, "bold"),
                                 justify = "center")
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.48,
                                 text    = f"Congratulations!\n{winning_team.team_color.title()} team wins!",
                                 fill    = winning_team.team_color,
                                 font    = ("NovaMono for Powerline", 26, "bold"),
                                 justify = "center")
        self.display.create_text(self.screen_dimensions.x / 2,
                                 self.screen_dimensions.y * 0.62,
                                 text    = f"Final score: {stadium.team_up.score} - {stadium.team_down.score}",
                                 fill    = "white",
                                 font    = ("NovaMono for Powerline", 20),
                                 justify = "center")

    def play(self, stadium : Football_field):
        self.display.update()
        if self.screen_state != "play":
            return
        self.display.delete("all")
        self.display.focus_set()
        self.draw_stadium_limits(stadium)
        stadium.check_steady_state()
        stadium.check_anomalies()
        if stadium.anomalies != None:
            if stadium.anomalies == "Goal_up":
                stadium.goal("Up", self)
            elif stadium.anomalies == "Goal_down":
                stadium.goal("Down", self)
            elif stadium.anomalies[0] == "out":
                stadium.out(self)
            elif stadium.anomalies[0] == "foul":
                stadium.foul(self)
        if self.screen_state != "play":
            return
        if (self.game_mode == "pve" and
                stadium.team_turn is stadium.team_up and
                stadium.steady_state):
            stadium.engine_move()
        self.show_element(self.ball)
        self.ball.step(stadium)
        for player in self.players_list:
            self.show_player(player, stadium)
            player.step(stadium)
        self.show_scoreboard(stadium)
        for team_i in [stadium.team_up, stadium.team_down]:
            if team_i.score >= 3:
                self.show_winner(team_i, stadium)
