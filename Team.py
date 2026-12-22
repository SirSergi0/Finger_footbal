from Coordinates import *
from Player import *
from Goalkeeper import *
import numpy as np

class Team:
    def __init__(self, field_dimensions, parameters, team, score : int = 0, color = "black"):
        self.team_color        = color
        self.score             = score
        self.team              = team
        self.number_of_players = parameters["equips"]["num_jugadors"]
        self.team_list         = self.get_players_list(field_dimensions, parameters)
        self.set_players_to_starting_position(field_dimensions)

    def get_players_list(self, field_dimensions: Coordinates, parameters: dict):
        players_list = [Goalkeeper(Coordinates(0, 0), parameters=parameters,
                                   number=1, team=self.team, color=self.team_color)]
        numbers = [3, 4, 11, 9, 10]
        number  = 2
        while len(numbers) < self.number_of_players - 1:
            if number not in numbers:
                numbers.append(number)
            number += 1
        for number in numbers[:self.number_of_players - 1]:
            players_list.append(Player(Coordinates(0, 0), parameters=parameters,
                                       number=number, team=self.team, color=self.team_color))
        return players_list

    def set_players_to_starting_position(self, field_dimensions):
        goalkeeper_y = 0.1 if self.team == "Up" else 0.9
        self.team_list[0].center = Coordinates(field_dimensions.x * 0.5,
                                               field_dimensions.y * goalkeeper_y)

        player_index             = 1
        row                      = 0
        field_players            = len(self.team_list) - 1
        rows                     = (field_players + 2) // 3
        while player_index < len(self.team_list):
            remaining      = len(self.team_list) - player_index
            players_in_row = min(3, remaining)
            if players_in_row == 1:
                x_positions = [0.5]
            elif players_in_row == 2:
                x_positions = [0.3, 0.7]
            else:
                x_positions = [0.2, 0.5, 0.8]
            y = 0.3
            if rows > 1:
                y += 0.1 * row / (rows - 1)
            if self.team == "Down":
                y = 1 - y
            for x in x_positions:
                self.team_list[player_index].center = Coordinates(field_dimensions.x * x,
                                                                  field_dimensions.y * y)
                player_index += 1
            row += 1


    def get_closest_player(self, cord : Coordinates):
        distance = np.inf
        for player in self.team_list:
            if (cord - player.center).lenght() < distance and not isinstance(player, Goalkeeper):
                closest  = player
                distance = (cord - player.center).lenght()
        return closest

    def get_goalkeeper(self):
        for player in self.team_list:
            if isinstance(player, Goalkeeper):
                return player
        return None
