class Coordinates:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def __add__(self, other : Coordinates):
        return(Coordinates(self.x + other.x, self.y + other.y))
    def __sub__(self, other : Coordinates):
        return(Coordinates(self.x - other.x, self.y - other.y))
    def __mul__(self, scalar):
        return Coordinates(self.x * scalar, self.y * scalar)
    def __truediv__(self, scalar):
        return Coordinates(self.x / scalar, self.y / scalar)
    def dot(self, other : Coordinates):
        return self.x * other.x + self.y * other.y
    def lenght(self):
        return (self.dot(self))**(0.5)
    def normalize(self):
        lenght = self.lenght()
        if lenght == 0:
            return Coordinates(1, 0)
        return Coordinates(self.x / lenght, self.y / lenght)
    def __repr__(self):
        return f"({self.x}, {self.y})"
