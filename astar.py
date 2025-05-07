import pygame
import copy
from board import boards
from menu import Menu
import math
import sys

# Constants
PACMAN_SPEED = 2
WIDTH = 900
HEIGHT = 950
screen = pygame.display.set_mode([WIDTH, HEIGHT])
level = copy.deepcopy(boards)

# Load ghost images
blinky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/red.png'), (45, 45))
<<<<<<< Updated upstream
=======
pinky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/pink.png'), (45, 45))
>>>>>>> Stashed changes
inky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/blue.png'), (45, 45))
clyde_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/orange.png'), (45, 45))
spooked_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/powerup.png'), (45, 45))
dead_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/dead.png'), (45, 45))

# Global variables from pacman.py
powerup = False
power_counter = 0
eaten_ghost = [False, False, False, False]
targets = []
blinky_dead = False
inky_dead = False
pyde_ddeadad = False
blinky_box = False
inky_box = False
clyde_box = False
pinky_box = False
moving = True
ghost_speeds = [2, 2, 2, 2]
pacman_pixel_path = []

# Utility for direction (optional: not used directly but for potential improvements)
DIRECTION_VECTORS = {
    0: (0, 1),   # Right
    1: (0, -1),  # Left
    2: (-1, 0),  # Up
    3: (1, 0),   # Down
}

# Ghost class
class Ghost:
    def __init__(self, x_coord, y_coord, target, speed, img, direct, dead, box, id):
        self.x_pos = x_coord
        self.y_pos = y_coord
        self.center_x = self.x_pos + 22
        self.center_y = self.y_pos + 22
        self.target = target
        self.speed = speed
        self.img = img
        self.direction = direct
        self.dead = dead
        self.in_box = box
        self.id = id
        self.turns, self.in_box = self.check_collisions()
        self.rect = self.draw()

    def draw(self):
        if (not powerup and not self.dead) or (eaten_ghost[self.id] and powerup and not self.dead):
            screen.blit(self.img, (self.x_pos, self.y_pos))
        elif powerup and not self.dead and not eaten_ghost[self.id]:
            screen.blit(spooked_img, (self.x_pos, self.y_pos))
        else:
            screen.blit(dead_img, (self.x_pos, self.y_pos))
        ghost_rect = pygame.rect.Rect((self.center_x - 18, self.center_y - 18), (36, 36))
        return ghost_rect

    def check_collisions(self):
        # R, L, U, D
        num1 = ((HEIGHT - 50) // 32)
        num2 = (WIDTH // 30)
        num3 = 15
        self.turns = [False, False, False, False]
        if 0 < self.center_x // 30 < 29:
            if level[(self.center_y - num3) // num1][self.center_x // num2] == 9:
                self.turns[2] = True
            if level[self.center_y // num1][(self.center_x - num3) // num2] < 3 \
                    or (level[self.center_y // num1][(self.center_x - num3) // num2] == 9 and (
                    self.in_box or self.dead)):
                self.turns[1] = True
            if level[self.center_y // num1][(self.center_x + num3) // num2] < 3 \
                    or (level[self.center_y // num1][(self.center_x + num3) // num2] == 9 and (
                    self.in_box or self.dead)):
                self.turns[0] = True
            if level[(self.center_y + num3) // num1][self.center_x // num2] < 3 \
                    or (level[(self.center_y + num3) // num1][self.center_x // num2] == 9 and (
                    self.in_box or self.dead)):
                self.turns[3] = True
            if level[(self.center_y - num3) // num1][self.center_x // num2] < 3 \
                    or (level[(self.center_y - num3) // num1][self.center_x // num2] == 9 and (
                    self.in_box or self.dead)):
                self.turns[2] = True

            if self.direction == 2 or self.direction == 3:
                if 12 <= self.center_x % num2 <= 18:
                    if level[(self.center_y + num3) // num1][self.center_x // num2] < 3 \
                            or (level[(self.center_y + num3) // num1][self.center_x // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[3] = True
                    if level[(self.center_y - num3) // num1][self.center_x // num2] < 3 \
                            or (level[(self.center_y - num3) // num1][self.center_x // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[2] = True
                if 12 <= self.center_y % num1 <= 18:
                    if level[self.center_y // num1][(self.center_x - num2) // num2] < 3 \
                            or (level[self.center_y // num1][(self.center_x - num2) // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[1] = True
                    if level[self.center_y // num1][(self.center_x + num2) // num2] < 3 \
                            or (level[self.center_y // num1][(self.center_x + num2) // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[0] = True

            if self.direction == 0 or self.direction == 1:
                if 12 <= self.center_x % num2 <= 18:
                    if level[(self.center_y + num3) // num1][self.center_x // num2] < 3 \
                            or (level[(self.center_y + num3) // num1][self.center_x // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[3] = True
                    if level[(self.center_y - num3) // num1][self.center_x // num2] < 3 \
                            or (level[(self.center_y - num3) // num1][self.center_x // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[2] = True
                if 12 <= self.center_y % num1 <= 18:
                    if level[self.center_y // num1][(self.center_x - num3) // num2] < 3 \
                            or (level[self.center_y // num1][(self.center_x - num3) // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[1] = True
                    if level[self.center_y // num1][(self.center_x + num3) // num2] < 3 \
                            or (level[self.center_y // num1][(self.center_x + num3) // num2] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[0] = True
        else:
            self.turns[0] = True
            self.turns[1] = True
        if 340 < self.x_pos < 560 and 340 < self.y_pos < 500:
            self.in_box = True
        else:
            self.in_box = False
        return self.turns, self.in_box

    def move_clyde(self):
        # r, l, u, d
        # clyde is going to turn whenever advantageous for pursuit
        if self.direction == 0:
            if self.target[0] > self.x_pos and self.turns[0]:
                self.x_pos += self.speed
            elif not self.turns[0]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
            elif self.turns[0]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                if self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                else:
                    self.x_pos += self.speed
        elif self.direction == 1:
            if self.target[1] > self.y_pos and self.turns[3]:
                self.direction = 3
            elif self.target[0] < self.x_pos and self.turns[1]:
                self.x_pos -= self.speed
            elif not self.turns[1]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[1]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                if self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                else:
                    self.x_pos -= self.speed
        elif self.direction == 2:
            if self.target[0] < self.x_pos and self.turns[1]:
                self.direction = 1
                self.x_pos -= self.speed
            elif self.target[1] < self.y_pos and self.turns[2]:
                self.direction = 2
                self.y_pos -= self.speed
            elif not self.turns[2]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[2]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                else:
                    self.y_pos -= self.speed
        elif self.direction == 3:
            if self.target[1] > self.y_pos and self.turns[3]:
                self.y_pos += self.speed
            elif not self.turns[3]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[3]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                else:
                    self.y_pos += self.speed
        if self.x_pos < -30:
            self.x_pos = 900
        elif self.x_pos > 900:
            self.x_pos - 30
        return self.x_pos, self.y_pos, self.direction

    def move_blinky(self):
        # r, l, u, d
        # blinky is going to turn whenever colliding with walls, otherwise continue straight
        if self.direction == 0:
            if self.target[0] > self.x_pos and self.turns[0]:
                self.x_pos += self.speed
            elif not self.turns[0]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
            elif self.turns[0]:
                self.x_pos += self.speed
        elif self.direction == 1:
            if self.target[0] < self.x_pos and self.turns[1]:
                self.x_pos -= self.speed
            elif not self.turns[1]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[1]:
                self.x_pos -= self.speed
        elif self.direction == 2:
            if self.target[1] < self.y_pos and self.turns[2]:
                self.direction = 2
                self.y_pos -= self.speed
            elif not self.turns[2]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
            elif self.turns[2]:
                self.y_pos -= self.speed
        elif self.direction == 3:
            if self.target[1] > self.y_pos and self.turns[3]:
                self.y_pos += self.speed
            elif not self.turns[3]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
            elif self.turns[3]:
                self.y_pos += self.speed
        if self.x_pos < -30:
            self.x_pos = 900
        elif self.x_pos > 900:
            self.x_pos - 30
        return self.x_pos, self.y_pos, self.direction

    def move_inky(self):
        # r, l, u, d
        # inky turns up or down at any point to pursue, but left and right only on collision
        if self.direction == 0:
            if self.target[0] > self.x_pos and self.turns[0]:
                self.x_pos += self.speed
            elif not self.turns[0]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
            elif self.turns[0]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                if self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                else:
                    self.x_pos += self.speed
        elif self.direction == 1:
            if self.target[1] > self.y_pos and self.turns[3]:
                self.direction = 3
            elif self.target[0] < self.x_pos and self.turns[1]:
                self.x_pos -= self.speed
            elif not self.turns[1]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[1]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                if self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                else:
                    self.x_pos -= self.speed
        elif self.direction == 2:
            if self.target[1] < self.y_pos and self.turns[2]:
                self.direction = 2
                self.y_pos -= self.speed
            elif not self.turns[2]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[2]:
                self.y_pos -= self.speed
        elif self.direction == 3:
            if self.target[1] > self.y_pos and self.turns[3]:
                self.y_pos += self.speed
            elif not self.turns[3]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[3]:
                self.y_pos += self.speed
        if self.x_pos < -30:
            self.x_pos = 900
        elif self.x_pos > 900:
            self.x_pos - 30
        return self.x_pos, self.y_pos, self.direction

    def move_pinky(self):
        # r, l, u, d
        # inky is going to turn left or right whenever advantageous, but only up or down on collision
        if self.direction == 0:
            if self.target[0] > self.x_pos and self.turns[0]:
                self.x_pos += self.speed
            elif not self.turns[0]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
            elif self.turns[0]:
                self.x_pos += self.speed
        elif self.direction == 1:
            if self.target[1] > self.y_pos and self.turns[3]:
                self.direction = 3
            elif self.target[0] < self.x_pos and self.turns[1]:
                self.x_pos -= self.speed
            elif not self.turns[1]:
                if self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[1]:
                self.x_pos -= self.speed
        elif self.direction == 2:
            if self.target[0] < self.x_pos and self.turns[1]:
                self.direction = 1
                self.x_pos -= self.speed
            elif self.target[1] < self.y_pos and self.turns[2]:
                self.direction = 2
                self.y_pos -= self.speed
            elif not self.turns[2]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] > self.y_pos and self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[3]:
                    self.direction = 3
                    self.y_pos += self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[2]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                else:
                    self.y_pos -= self.speed
        elif self.direction == 3:
            if self.target[1] > self.y_pos and self.turns[3]:
                self.y_pos += self.speed
            elif not self.turns[3]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.target[1] < self.y_pos and self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[2]:
                    self.direction = 2
                    self.y_pos -= self.speed
                elif self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                elif self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
            elif self.turns[3]:
                if self.target[0] > self.x_pos and self.turns[0]:
                    self.direction = 0
                    self.x_pos += self.speed
                elif self.target[0] < self.x_pos and self.turns[1]:
                    self.direction = 1
                    self.x_pos -= self.speed
                else:
                    self.y_pos += self.speed
        if self.x_pos < -30:
            self.x_pos = 900
        elif self.x_pos > 900:
            self.x_pos - 30
        return self.x_pos, self.y_pos, self.direction

# Drawing functions
def draw_player(screen, player_images, counter, direction, player_x, player_y):
    # 0-RIGHT, 1-LEFT, 2-UP, 3-DOWN
    if direction == 0:  # Right
        screen.blit(player_images[counter // 5], (player_x, player_y))
    elif direction == 1:  # Left
        screen.blit(pygame.transform.flip(player_images[counter // 5], True, False), (player_x, player_y))
    elif direction == 2:  # Up
        screen.blit(pygame.transform.rotate(player_images[counter // 5], 90), (player_x, player_y))
    elif direction == 3:  # Down
        screen.blit(pygame.transform.rotate(player_images[counter // 5], 270), (player_x, player_y))

def draw_board(screen, level, flicker, color, HEIGHT, WIDTH, PI):
    num1 = ((HEIGHT - 50) // 32)
    num2 = (WIDTH // 30)
    for i in range(len(level)):
        for j in range(len(level[i])):
            if level[i][j] == 1:
                pygame.draw.circle(screen, 'white', (j * num2 + (0.5 * num2), i * num1 + (0.5 * num1)), 4)
            if level[i][j] == 2 and not flicker:
                pygame.draw.circle(screen, 'white', (j * num2 + (0.5 * num2), i * num1 + (0.5 * num1)), 10)
            if level[i][j] == 3:
                pygame.draw.line(screen, color, (j * num2 + (0.5 * num2), i * num1),
                                 (j * num2 + (0.5 * num2), i * num1 + num1), 3)
            if level[i][j] == 4:
                pygame.draw.line(screen, color, (j * num2, i * num1 + (0.5 * num1)),
                                 (j * num2 + num2, i * num1 + (0.5 * num1)), 3)
            if level[i][j] == 5:
                pygame.draw.arc(screen, color, [(j * num2 - (num2 * 0.4)) - 2, (i * num1 + (0.5 * num1)), num2, num1],
                                0, PI / 2, 3)
            if level[i][j] == 6:
                pygame.draw.arc(screen, color,
                                [(j * num2 + (num2 * 0.5)), (i * num1 + (0.5 * num1)), num2, num1], PI / 2, PI, 3)
            if level[i][j] == 7:
                pygame.draw.arc(screen, color, [(j * num2 + (num2 * 0.5)), (i * num1 - (0.4 * num1)), num2, num1], PI,
                                3 * PI / 2, 3)
            if level[i][j] == 8:
                pygame.draw.arc(screen, color,
                                [(j * num2 - (num2 * 0.4)) - 2, (i * num1 - (0.4 * num1)), num2, num1], 3 * PI / 2,
                                2 * PI, 3)
            if level[i][j] == 9:
                pygame.draw.line(screen, 'white', (j * num2, i * num1 + (0.5 * num1)),
                                 (j * num2 + num2, i * num1 + (0.5 * num1)), 3)

def draw_misc(screen, font, score, powerup, lives, player_images):
    score_text = font.render(f'Score: {score}', True, 'white')
    screen.blit(score_text, (10, 920))
    if powerup:
        pygame.draw.circle(screen, 'blue', (140, 930), 15)
    for i in range(lives):
        screen.blit(pygame.transform.scale(player_images[0], (30, 30)), (650 + i * 40, 915))

# Node class for A*
class Node:
    def __init__(self, position, parent=None):
        self.position = position  # (row, col)
        self.parent = parent
        self.g = 0
        self.h = 0
        self.f = 0

    def __eq__(self, other):
        return self.position == other.position

# Heuristic
def heuristic(pos0, pos1, current_pos=None, level=None, ghosts=None, is_power_pellet=False, powerup=False):
    # Base cost (Manhattan distance)
    base_cost = abs(pos0[0] - pos1[0]) + abs(pos0[1] - pos1[1])
    
    if current_pos and level and ghosts and not powerup:
        # Ghost avoidance cost (only when not in powerup mode)
        ghost_cost = 0
        for ghost in ghosts:
            ghost_row = ghost.center_y // ((HEIGHT - 50) // 32)
            ghost_col = ghost.center_x // (WIDTH // 30)
            ghost_dist = abs(pos0[0] - ghost_row) + abs(pos0[1] - ghost_col)
            if ghost_dist < 8:  # Increased ghost detection range
                ghost_cost += (8 - ghost_dist) * 200  # Increased avoidance strength

        # Pellet density bonus
        pellet_bonus = 0
        if not is_power_pellet:  # Only consider pellet density for regular pellet collection
            scan_radius = 3
            pellet_count = 0
            cells_checked = 0
            
            for row in range(max(0, pos0[0] - scan_radius), min(len(level), pos0[0] + scan_radius + 1)):
                for col in range(max(0, pos0[1] - scan_radius), min(len(level[0]), pos0[1] + scan_radius + 1)):
                    if level[row][col] == 1:  # Regular pellet
                        pellet_count += 1
                    cells_checked += 1
            
            if cells_checked > 0:
                pellet_bonus = (pellet_count / cells_checked) * 50

        return base_cost + ghost_cost - pellet_bonus
    
    return base_cost

# Neighbors
def get_neighbors(position, level):
    neighbors = []
    row, col = position
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for d_row, d_col in directions:
        new_row, new_col = row + d_row, col + d_col
        if 0 <= new_row < len(level) and 0 <= new_col < len(level[0]):
            if level[new_row][new_col] < 3:  # Walkable
                neighbors.append((new_row, new_col))
    return neighbors

# A* Algorithm
def astar_pathfinding(start, goal, level, ghosts=None, is_power_pellet=False, powerup=False):
    open_list = [Node(start)]
    closed_list = []
    goal_node = Node(goal)

    while open_list:
        current_node = min(open_list, key=lambda node: node.f)
        open_list.remove(current_node)
        closed_list.append(current_node)

        if current_node == goal_node:
            path = []
            while current_node:
                path.append(current_node.position)
                current_node = current_node.parent
            return path[::-1]

        for neighbor_pos in get_neighbors(current_node.position, level):
            neighbor_node = Node(neighbor_pos, current_node)

            if neighbor_node in closed_list:
                continue

            neighbor_node.g = current_node.g + 1
            neighbor_node.h = heuristic(neighbor_node.position, goal_node.position, 
                                      current_node.position, level, ghosts, 
                                      is_power_pellet, powerup)
            neighbor_node.f = neighbor_node.g + neighbor_node.h

            if any(neighbor_node == node and neighbor_node.g >= node.g for node in open_list):
                continue

            open_list.append(neighbor_node)

    return []

# Convert tile path to pixel path
def path_to_pixel_path(tile_path, HEIGHT, WIDTH):
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30

    pixel_path = []
    for row, col in tile_path:
        pixel_x = col * num2 + (num2 // 2) - 22
        pixel_y = row * num1 + (num1 // 2) - 22
        pixel_path.append((pixel_x, pixel_y))

    return pixel_path

def find_power_pellet(level, current_pos, search_radius=10):
    height = len(level)
    width = len(level[0])
    
    start_row = max(0, current_pos[0] - search_radius)
    end_row = min(height, current_pos[0] + search_radius)
    start_col = max(0, current_pos[1] - search_radius)
    end_col = min(width, current_pos[1] + search_radius)
    
    best_power = None
    min_distance = float('inf')
    
    # First try local search
    for row in range(start_row, end_row):
        for col in range(start_col, end_col):
            if level[row][col] == 2:
                distance = abs(row - current_pos[0]) + abs(col - current_pos[1])
                if distance < min_distance:
                    min_distance = distance
                    best_power = (row, col)
    
    # If no power pellet found in local search, search entire board
    if best_power is None:
        for row in range(height):
            for col in range(width):
                if level[row][col] == 2:
                    distance = abs(row - current_pos[0]) + abs(col - current_pos[1])
                    if distance < min_distance:
                        min_distance = distance
                        best_power = (row, col)
    
    return best_power

def find_closest_ghost(ghosts, current_pos, num1=((HEIGHT - 50) // 32), num2=(WIDTH // 30)):
    closest = None
    min_dist = float('inf')
    for ghost in ghosts:
        if not ghost.dead and not eaten_ghost[ghost.id]:
            ghost_row = ghost.center_y // num1
            ghost_col = ghost.center_x // num2
            dist = abs(current_pos[0] - ghost_row) + abs(current_pos[1] - ghost_col)
            if dist < min_dist:
                min_dist = dist
                closest = (ghost_row, ghost_col)
    return closest

def find_closest_pellet(level, current_pos):
    height = len(level)
    width = len(level[0])
    search_radius = 10
    
    start_row = max(0, current_pos[0] - search_radius)
    end_row = min(height, current_pos[0] + search_radius)
    start_col = max(0, current_pos[1] - search_radius)
    end_col = min(width, current_pos[1] + search_radius)
    
    best_target = None
    min_distance = float('inf')
    
    # Local search first
    for row in range(start_row, end_row):
        for col in range(start_col, end_col):
            if level[row][col] == 1:
                distance = abs(row - current_pos[0]) + abs(col - current_pos[1])
                if distance < min_distance:
                    min_distance = distance
                    best_target = (row, col)
    
    # If no pellet found locally, search entire board
    if best_target is None:
        for row in range(height):
            for col in range(width):
                if level[row][col] == 1:
                    distance = abs(row - current_pos[0]) + abs(col - current_pos[1])
                    if distance < min_distance:
                        min_distance = distance
                        best_target = (row, col)
    
    return best_target

def find_priority_target(level, current_pos, ghosts, powerup):
    # Check if there are any pellets left
    pellets_exist = any(cell in (1, 2) for row in level for cell in row)
    if not pellets_exist:
        return None
        
    if powerup:
        # During powerup, target closest vulnerable ghost
        target = find_closest_ghost(ghosts, current_pos)
        if target:
            return target, True  # Second param indicates if target is a ghost
            
    # Look for power pellets first
    power_target = find_power_pellet(level, current_pos)
    if power_target:
        return power_target, False
        
    # Finally, look for optimal regular pellet path
    regular_target = find_optimal_pellet_path(level, current_pos, ghosts)
    return regular_target, False

def find_optimal_pellet_path(level, current_pos, ghosts):
    best_target = None
    best_score = float('-inf')
    
    # Increased search radius for much better lookahead
    for radius in range(5, 40, 5):  # Search up to 40 tiles away
        start_row = max(0, current_pos[0] - radius)
        end_row = min(len(level), current_pos[0] + radius)
        start_col = max(0, current_pos[1] - radius)
        end_col = min(len(level[0]), current_pos[1] + radius)
        
        for row in range(start_row, end_row):
            for col in range(start_col, end_col):
                if level[row][col] == 1:  # Regular pellet
                    # Calculate full path to target
                    test_path = astar_pathfinding((current_pos[0], current_pos[1]), 
                                                (row, col), level, ghosts)
                    if not test_path:
                        continue
                    
                    # Count pellets along the entire path
                    path_pellets = sum(1 for pos in test_path 
                                     if level[pos[0]][pos[1]] == 1)
                    
                    # Calculate path metrics
                    distance = len(test_path)
                    pellet_density = path_pellets / distance if distance > 0 else 0
                    
                    # Enhanced ghost avoidance
                    ghost_penalty = 0
                    for ghost in ghosts:
                        ghost_row = ghost.center_y // ((HEIGHT - 50) // 32)
                        ghost_col = ghost.center_x // (WIDTH // 30)
                        min_ghost_dist = min(abs(p[0] - ghost_row) + abs(p[1] - ghost_col) 
                                           for p in test_path)
                        if min_ghost_dist < 8:  # Look further ahead for ghosts
                            ghost_penalty += (8 - min_ghost_dist) * 200  # Stronger avoidance
                    
                    # New scoring system prioritizing pellet-rich paths:
                    # - Remove distance penalty
                    # - Much higher weights for pellets and density
                    # - Maintain ghost avoidance
                    score = (path_pellets * 500) + (pellet_density * 2000) - ghost_penalty
                    
                    if score > best_score:
                        best_score = score
                        best_target = (row, col)
        
        if best_target:
            break
            
    return best_target

# Pacman movement function
def autonomous_pacman_move(player_x, player_y, level, HEIGHT, WIDTH, ghosts):
    global pacman_pixel_path, powerup

    # Initialize direction state if not exists
    if not hasattr(autonomous_pacman_move, 'current_direction'):
        autonomous_pacman_move.current_direction = 0  # Start facing right

    # Calculate current tile position
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    center_x = player_x + 23
    center_y = player_y + 24
    player_row = center_y // num1
    player_col = center_x // num2

    # If we need a new path
    if not pacman_pixel_path:
        # Get target and target type based on current game state
        target_info = find_priority_target(level, (player_row, player_col), ghosts, powerup)
        
        if not target_info:
            return player_x, player_y, autonomous_pacman_move.current_direction

        target, is_ghost = target_info
        
        # Calculate path based on target type
        tile_path = astar_pathfinding((player_row, player_col), target, level, 
                                     ghosts if not powerup else None,  # Only consider ghosts when not powered up
                                     not is_ghost and level[target[0]][target[1]] == 2,  # is_power_pellet
                                     powerup)  # powerup state
        
        if tile_path:
            pacman_pixel_path = path_to_pixel_path(tile_path, HEIGHT, WIDTH)

    # If we have a path, follow it
    if pacman_pixel_path:
        target_x, target_y = pacman_pixel_path[0]
        
        # Calculate movement vector
        dx = target_x - player_x
        dy = target_y - player_y
        
        # Update direction based on primary movement axis
        if abs(dx) > abs(dy):
            # Horizontal movement is primary
            if dx > 0:  # Moving right
                autonomous_pacman_move.current_direction = 0
            else:  # Moving left
                autonomous_pacman_move.current_direction = 1
        else:
            # Vertical movement is primary
            if dy > 0:  # Moving down
                autonomous_pacman_move.current_direction = 3
            else:  # Moving up
                autonomous_pacman_move.current_direction = 2
        
        # Move towards target with speed limit
        if abs(dx) <= PACMAN_SPEED and abs(dy) <= PACMAN_SPEED:
            # Close enough to target - snap to it
            player_x, player_y = target_x, target_y
            pacman_pixel_path.pop(0)
        else:
            # Move towards target at constant speed
            if dx != 0:
                player_x += PACMAN_SPEED if dx > 0 else -PACMAN_SPEED
            if dy != 0:
                player_y += PACMAN_SPEED if dy > 0 else -PACMAN_SPEED
        
        # Handle screen wrap-around
        if player_x > 900:
            player_x = -47
        elif player_x < -50:
            player_x = 897

    return player_x, player_y, autonomous_pacman_move.current_direction

# Check collision
def check_collision(score, player_x, player_y, level):
    global powerup, power_counter, eaten_ghost
    num1 = (HEIGHT - 50) // 32
    num2 = (WIDTH // 30)
    center_x = player_x + 23
    center_y = player_y + 24

    if 0 < player_x < 870:
        row = center_y // num1
        col = center_x // num2
        if level[row][col] == 1:
            level[row][col] = 0
            score += 10
        elif level[row][col] == 2:
            level[row][col] = 0
            score += 50
            powerup = True
            power_counter = 0
            eaten_ghost = [False, False, False, False]

    return score

# Start game function
def start_game():
    pygame.init()
    pygame.display.set_caption('Pacman - Autonomous A*')

    # Global variables needed for ghost states
    global eaten_ghost, powerup, power_counter
    
    # Initialize game components
    menu = Menu(screen)
    menu.set_active_algorithm('A*')
    timer = pygame.time.Clock()
    fps = 60
    font = pygame.font.Font('freesansbold.ttf', 20)
    color = 'blue'
    PI = math.pi
    counter = 0
    flicker = False
    score = 0
    lives = 3
    eaten_ghost = [False, False, False, False]
    powerup = False
    power_counter = 0
    
    # Load player images
    player_images = []
    for i in range(1, 5):
        player_images.append(pygame.transform.scale(
            pygame.image.load(f'assets/player_images/{i}.png'), (45, 45)))

    # Initial positions
    player_x = 450
    player_y = 663

    # Initialize ghosts
    blinky = Ghost(56, 58, (player_x, player_y), 2, blinky_img, 0, False, False, 0)
    inky = Ghost(440, 388, (player_x, player_y), 2, inky_img, 2, False, False, 1)
    clyde = Ghost(440, 438, (player_x, player_y), 2, clyde_img, 2, False, False, 3)

    running = True
    while running:
        timer.tick(fps)

        # Update counter and flicker state
        if counter < 19:
            counter += 1
            if counter > 3:
                flicker = False
        else:
            counter = 0
            flicker = True

        # Check win condition
        pellets_remain = any(cell in (1, 2) for row in level for cell in row)
        if not pellets_remain:
            screen.fill('black')
            draw_board(screen, level, flicker, color, HEIGHT, WIDTH, PI)
            draw_misc(screen, font, score, powerup, lives, player_images)
            win_text = font.render('Victory! All pellets collected!', True, 'green')
            screen.blit(win_text, (WIDTH // 2 - 150, HEIGHT // 2))
            pygame.display.flip()
            pygame.time.wait(3000)
            pygame.quit()
            sys.exit()

        # Move Pacman and get new direction
        player_x, player_y, current_direction = autonomous_pacman_move(
            player_x, player_y, level, HEIGHT, WIDTH,
            [blinky, inky, clyde]
        )

        # Check collisions and update score
        score = check_collision(score, player_x, player_y, level)
        
        # Handle powerup timer
        if powerup and power_counter < 600:
            power_counter += 1
        elif powerup and power_counter >= 600:
            power_counter = 0
            powerup = False
            eaten_ghost = [False, False, False, False]
        
        # Set ghost speeds based on state
        if powerup:
            ghost_speeds = [1, 1, 1, 1]
        else:
            ghost_speeds = [2, 2, 2, 2]
            
        if eaten_ghost[0]:
            ghost_speeds[0] = 2
        if eaten_ghost[1]:
            ghost_speeds[1] = 2
        if eaten_ghost[2]:
            ghost_speeds[2] = 2
        if eaten_ghost[3]:
            ghost_speeds[3] = 2
        if blinky.dead:
            ghost_speeds[0] = 4
        if inky.dead:
            ghost_speeds[1] = 4
        if clyde.dead:
            ghost_speeds[3] = 4

        for ghost, speed in zip([blinky, inky, clyde], ghost_speeds[:3]):
            ghost.speed = speed
            
        # Draw circle for collision detection
        player_circle = pygame.draw.circle(screen, 'black', (player_x + 23, player_y + 24), 20, 2)
        
        # Check ghost collisions
        if not powerup:
            for ghost in [blinky, inky, clyde]:
                if player_circle.colliderect(ghost.draw()) and not ghost.dead:
                    if lives > 0:
                        lives -= 1
                        # Reset game state
                        powerup = False
                        power_counter = 0
                        player_x = 450
                        player_y = 663
                        
                        # Reset pathfinding
                        global pacman_pixel_path
                        pacman_pixel_path = []
                        if hasattr(autonomous_pacman_move, 'current_direction'):
                            delattr(autonomous_pacman_move, 'current_direction')
                        
                        # Reset ghosts
                        blinky = Ghost(56, 58, (player_x, player_y), 2, blinky_img, 0, False, False, 0)
                        inky = Ghost(440, 388, (player_x, player_y), 2, inky_img, 2, False, False, 1)
                        clyde = Ghost(440, 438, (player_x, player_y), 2, clyde_img, 2, False, False, 3)
                        eaten_ghost = [False, False, False, False]
                        break
                    else:
                        running = False
        elif powerup:
            for ghost in [blinky, inky, clyde]:
                if player_circle.colliderect(ghost.draw()) and not ghost.dead and not eaten_ghost[ghost.id]:
                    ghost.dead = True
                    ghost.death_timer = 0  # Start timer for revival
                    eaten_ghost[ghost.id] = True
                    score += (2 ** eaten_ghost.count(True)) * 100

        # Drawing
        screen.fill('black')
        draw_board(screen, level, flicker, color, HEIGHT, WIDTH, PI)
        
        # Draw Pacman with current direction and animation frame
        draw_player(screen, player_images, counter, current_direction, player_x, player_y)

        # Get targets using pacman.py's exact get_targets function
        if player_x < 450:
            runaway_x = 900
        else:
            runaway_x = 0
        if player_y < 450:
            runaway_y = 900
        else:
            runaway_y = 0
        return_target = (380, 400)  # Box center for dead ghosts
        box_exit = (400, 100)       # Target to exit box
        targets = []
        
        # Blinky targeting
        if powerup:
            if not blinky.dead and not eaten_ghost[0]:
                blink_target = (runaway_x, runaway_y)
            elif not blinky.dead and eaten_ghost[0]:
                if 340 < blinky.x_pos < 560 and 340 < blinky.y_pos < 500:
                    blink_target = (400, 100)
                else:
                    blink_target = (player_x, player_y)
            else:
                blink_target = return_target
        else:
            if not blinky.dead:
                if 340 < blinky.x_pos < 560 and 340 < blinky.y_pos < 500:
                    blink_target = (400, 100)
                else:
                    blink_target = (player_x, player_y)
            else:
                blink_target = return_target
        targets.append(blink_target)
        
        # Inky targeting
        if powerup:
            if not inky.dead and not eaten_ghost[1]:
                ink_target = (runaway_x, player_y)
            elif not inky.dead and eaten_ghost[1]:
                if 340 < inky.x_pos < 560 and 340 < inky.y_pos < 500:
                    ink_target = (400, 100)
                else:
                    ink_target = (player_x, player_y)
            else:
                ink_target = return_target
        else:
            if not inky.dead:
                if 340 < inky.x_pos < 560 and 340 < inky.y_pos < 500:
                    ink_target = (400, 100)
                else:
                    ink_target = (player_x, player_y)
            else:
                ink_target = return_target
        targets.append(ink_target)
        
        # Clyde targeting
        if powerup:
            if not clyde.dead and not eaten_ghost[3]:
                clyd_target = (450, 450)
            elif not clyde.dead and eaten_ghost[3]:
                if 340 < clyde.x_pos < 560 and 340 < clyde.y_pos < 500:
                    clyd_target = (400, 100)
                else:
                    clyd_target = (player_x, player_y)
            else:
                clyd_target = return_target
        else:
            if not clyde.dead:
                if 340 < clyde.x_pos < 560 and 340 < clyde.y_pos < 500:
                    clyd_target = (400, 100)
                else:
                    clyd_target = (player_x, player_y)
            else:
                clyd_target = return_target
        targets.append(clyd_target)
        
        # Set targets for ghosts
        for ghost, target in zip([blinky, inky, clyde], targets):
            ghost.target = target

        # Move ghosts
        if not blinky.dead:
            blinky.x_pos, blinky.y_pos, blinky.direction = blinky.move_blinky()
        else:
            blinky.x_pos, blinky.y_pos, blinky.direction = blinky.move_clyde()
        if not inky.dead:
            inky.x_pos, inky.y_pos, inky.direction = inky.move_inky()
        else:
            inky.x_pos, inky.y_pos, inky.direction = inky.move_clyde()
        if not clyde.dead:
            clyde.x_pos, clyde.y_pos, clyde.direction = clyde.move_clyde()
        else:
            clyde.x_pos, clyde.y_pos, clyde.direction = clyde.move_clyde()

        # Update center positions
        for ghost in [blinky, inky, clyde]:
            ghost.center_x = ghost.x_pos + 22
            ghost.center_y = ghost.y_pos + 22

        # Draw ghosts
        blinky.draw()
        inky.draw()
        clyde.draw()

        # Draw score and other UI elements
        draw_misc(screen, font, score, powerup, lives, player_images)

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            # Handle menu events
            menu.handle_event(event)

        # Ghost revival checks - 5 seconds = 300 frames (at 60 fps)
        # for ghost in [blinky, inky, clyde]:
        #     if ghost.dead:
        #         ghost.death_timer += 1
        #         if ghost.death_timer >= 300:  # 5 seconds at 60 fps
        #             ghost.dead = False
        #             ghost.death_timer = 0
        #             eaten_ghost[ghost.id] = False

        # Check if dead ghosts have reached the box and can be revived
        if blinky.in_box and blinky.dead:
            blinky.dead = False
        if inky.in_box and inky.dead:
            inky.dead = False
        if clyde.in_box and clyde.dead:
            clyde.dead = False

        # Draw menu
        menu.draw()

        # Update display
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    start_game()
