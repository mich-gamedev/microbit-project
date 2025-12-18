from microbit import *
import time
import random

TICK_DELTA = 1/10

img = [
    "00000:",
    "00000:",
    "00000:",
    "00000:",
    "00000:",
]

def reset_img():
    global img
    img = [
    "00000:",
    "00000:",
    "00000:",
    "00000:",
    "00000:",
]

def replace_pixel(x: int, y: int, char: chr):
    original = img[y]
    img[y] = original[:x] + char + original[x+1:]
def img_from(data: list):
    result = ""
    for i in img:
        result += i
    return Image(result)
def draw():
    display.show(img_from(img))
    reset_img()

class vec2i:
    x: int
    y: int
    def __init__(self, x:int, y:int):
        self.x = x ; self.y = y
    
    def __add__(self, vec):
        return vec2i(self.x + vec.x, self.y + vec.y)

    def __sub__(self, vec):
        return vec2i(self.x - vec.x, self.y - vec.y)
    
    def __eq__(self, value):
        return self.x == value.x and self.y == value.y


class Player:
    position: int = 0

    POSITIONS: list = [
        vec2i(1, 0), vec2i(2, 0), vec2i(3, 0), vec2i(4, 0),
        vec2i(4, 1), vec2i(4, 2), vec2i(4, 3), vec2i(4, 4),
        vec2i(3, 4), vec2i(2, 4), vec2i(1, 4), vec2i(0, 4),
        vec2i(0, 3), vec2i(0, 2), vec2i(0, 1), vec2i(0, 0),
    ]

    def set_position(self, position: int) -> None:
        self.position = position % len(Player.POSITIONS)

class Ball:
    position: list = vec2i(3, 3)
    direction: list = [vec2i(1, 1), vec2i(-1, 1), vec2i(-1, -1), vec2i(1, -1)] [random.randint(0, 3)]
    time_until_move: float = .5

    def move(self) -> list:
        self.position += self.direction
        if self.position.x >= 4:
            self.direction.x = -1

        elif self.position.x <= 0:
            self.direction.x = 1

        if self.position.y >= 4:
            self.direction.y = -1

        elif self.position.y <= 0:
            self.direction.y = 1

player : Player = Player()
balls: list = [Ball()]
ball_flash: bool = True

def run():
    global ball_flash
    while True:
        button_a_pressed = button_a.is_pressed() or button_a.was_pressed()
        button_b_pressed = button_b.is_pressed() or button_b.was_pressed()
        #region player logic
        player.set_position(player.position + (1 if button_b_pressed else -1 if button_a_pressed else 0))
        #endregion
        #region player drawing
        for i in [-1, 0, 1]:
            pos = Player.POSITIONS[(player.position + i) % len(Player.POSITIONS)]
            replace_pixel(pos.x, pos.y, "4")
        #endregion
        for i in balls:
            ball: Ball = i
            #region ball logic
            ball.time_until_move -= TICK_DELTA
            if ball.time_until_move <= 0:
                ball.move()
                ball.time_until_move = .3
            #endregion
            #region ball drawing
            replace_pixel(ball.position.x, ball.position.y, "9" if ball_flash else "0")
            ball_flash = not ball_flash
            #endregion


        draw()
        time.sleep(TICK_DELTA)

run()