from microbit import *
import time
import random
TICK_DELTA = 1./30.
class Dir:
    RIGHT = 0
    DOWN  = 1
    LEFT  = 2
    UP    = 3
    UNDEF = -1
DIRS = [Dir.RIGHT, Dir.DOWN, Dir.LEFT, Dir.UP]
points = 0
enemy_spawn_wait_time: float = 3
img : list = [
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
skull_img = Image(
    "09990:"
    "90909:"
    "99099:"
    "09990:"
    "09090:"
)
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
def rand_dir() -> Dir:
    return DIRS[random.randint(0, 3)]
last_dir: Dir = Dir.UNDEF
class Enemy:
    DEFAULT_MOVE_TIME = 1
    distance: int = 2
    time_until_move: float = DEFAULT_MOVE_TIME
    flash: bool = True
    dir: Dir = Dir.RIGHT
    def __init__(self, dir = Dir.UNDEF):
        global last_dir
        self.dir = dir if dir != Dir.UNDEF else rand_dir()
        if self.dir == last_dir:
            self.dir = dir if dir != Dir.UNDEF else rand_dir()
        last_dir = self.dir
class Player:
    PIXEL_DATA = {
        Dir.RIGHT : [[3, 1], [3, 2], [3, 3]],
        Dir.DOWN  : [[1, 3], [2, 3], [3, 3]],
        Dir.LEFT  : [[1, 1], [1, 2], [1, 3]],
        Dir.UP    : [[1, 1], [2, 1], [3, 1]],
    }
    dir: Dir = Dir.RIGHT
    hp: int = 3
    cant_harm_for: float = 0
    def harm(self, amount: int) -> bool:
        global enemy_spawn_wait_time
        if self.cant_harm_for > 0: return False
        old_hp = self.hp
        self.hp -= amount
        if self.hp > 0:
            display.scroll(str(old_hp) + " " + str(self.hp), delay=75, monospace=True)
            time.sleep(.3)
        else:
            display.show(skull_img)
            time.sleep(1)
        self.cant_harm_for = .3
        enemies.clear()
        enemy_spawn_wait_time = 1
        return True
enemies : list = []
player = Player()
def get_wait_time(x: float):
    return max((-.025 * (x ** .9)) + 1.75, .1)
def get_spawn_count(x: float):
    return max(int(.11 * (x ** .5)), 1)
def run():
    global enemy_spawn_wait_time
    global points
    while player.hp > 0:
        #region player logic
        attacking = button_a.was_pressed()
        if player.cant_harm_for > 0:
            player.cant_harm_for -= TICK_DELTA
        if button_b.was_pressed():
            player.dir = DIRS[(player.dir + 1) % len(DIRS)]
        #endregion
        #region player drawing
        for i in Player.PIXEL_DATA[player.dir]:
            replace_pixel(i[0], i[1], "9" if attacking else "4")
            pass
        for i in enemies:
            #region enemy logic
            enemy: Enemy = i
            enemy.time_until_move -= TICK_DELTA
            if enemy.time_until_move <= 0:
                enemy.distance -= 1
                enemy.time_until_move = Enemy.DEFAULT_MOVE_TIME
            if enemy.distance == 0:
                enemies.remove(enemy)
                player.harm(1)
            if attacking and enemy.dir == player.dir and enemy.distance == 1:
                enemies.remove(enemy)
                points += 1
            #endregion
            #region enemy drawing
            x = 0
            y = 0
            if enemy.dir in [Dir.UP, Dir.DOWN]:
                x = 2
                y = 2 + (enemy.distance * (1 if enemy.dir == Dir.DOWN else -1))
            else:
                x = 2 + (enemy.distance * (1 if enemy.dir == Dir.RIGHT else -1))
                y = 2
            replace_pixel(x, y, "9" if enemy.flash or enemy.time_until_move > .5 else "0")
            enemy.flash = not enemy.flash
            #endregion
        #region enemy spawning
        enemy_spawn_wait_time -= TICK_DELTA
        if enemy_spawn_wait_time <= 0:
            for i in range(get_spawn_count(points)):
                enemies.append(Enemy())
            enemy_spawn_wait_time = get_wait_time(points)
        #endregion\
        draw()
        time.sleep(TICK_DELTA)
    display.show(img_from(img))
run()