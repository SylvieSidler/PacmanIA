import pygame
import copy
from board import boards
from menu import Menu
import math
import sys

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

    def draw(self, screen):
        screen.blit(self.img, (self.x_pos, self.y_pos))
        return pygame.rect.Rect((self.center_x - 18, self.center_y - 18), (36, 36))

def draw_player(screen, player_images, counter, direction, player_x, player_y):
    if direction == 0:
        screen.blit(player_images[counter // 5], (player_x, player_y))
    elif direction == 1:
        screen.blit(pygame.transform.flip(player_images[counter // 5], True, False), (player_x, player_y))
    elif direction == 2:
        screen.blit(pygame.transform.rotate(player_images[counter // 5], 90), (player_x, player_y))
    elif direction == 3:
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

def pacman_astar_move(player_x, player_y, level):
    """
    A whatever algo pathfinding for Pacman
    Returns: new_x, new_y, new_direction
    To be implemented with a whatever algorithm
    For now, just returns current position and direction
    """
    # TODO: Implement a whatever pathfinding for Pacman
    return player_x, player_y, 0

def ghost_astar_move(ghost_x, ghost_y, target_x, target_y, level):
    """
    A* pathfinding for ghosts
    Returns: new_x, new_y, new_direction
    To be implemented with A* algorithm
    For now, just returns current position and direction
    """
    # TODO: Implement A* pathfinding for ghosts
    return ghost_x, ghost_y, 0

def draw_misc(screen, font, score, powerup, lives, player_images):
    score_text = font.render(f'Score: {score}', True, 'white')
    screen.blit(score_text, (10, 920))
    if powerup:
        pygame.draw.circle(screen, 'blue', (140, 930), 15)
    for i in range(lives):
        screen.blit(pygame.transform.scale(player_images[0], (30, 30)), (650 + i * 40, 915))

def start_game():
    pygame.init()
    WIDTH = 900
    HEIGHT = 950
    screen = pygame.display.set_mode([WIDTH, HEIGHT])
    pygame.display.set_caption('Pacman - A* Version')
    
    menu = Menu(screen)
    menu.set_active_algorithm('A*')
    timer = pygame.time.Clock()
    fps = 60
    font = pygame.font.Font('freesansbold.ttf', 20)
    level = copy.deepcopy(boards)
    color = 'blue'
    PI = math.pi
    
    # Game state
    score = 0
    powerup = False
    lives = 3
    counter = 0
    flicker = False
    
    # Load images
    player_images = []
    for i in range(1, 5):
        player_images.append(pygame.transform.scale(pygame.image.load(f'assets/player_images/{i}.png'), (45, 45)))
    blinky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/red.png'), (45, 45))
    pinky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/pink.png'), (45, 45))
    inky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/blue.png'), (45, 45))
    clyde_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/orange.png'), (45, 45))
    
    # Initialize positions
    player_x = 450
    player_y = 663
    direction = 0
    
    # Initialize ghosts
    blinky = Ghost(56, 58, (player_x, player_y), 2, blinky_img, 0, False, False, 0)
    pinky = Ghost(440, 438, (player_x, player_y), 2, pinky_img, 2, False, False, 2)
    inky = Ghost(440, 388, (player_x, player_y), 2, inky_img, 2, False, False, 1)
    clyde = Ghost(440, 438, (player_x, player_y), 2, clyde_img, 2, False, False, 3)
    
    running = True
    while running:
        timer.tick(fps)
        
        # Animation counter
        if counter < 19:
            counter += 1
            if counter > 3:
                flicker = False
        else:
            counter = 0
            flicker = True
            
        screen.fill('black')
        
        # Draw game elements
        draw_board(screen, level, flicker, color, HEIGHT, WIDTH, PI)
        draw_player(screen, player_images, counter, direction, player_x, player_y)
        
        # Draw ghosts in their initial positions
        blinky.draw(screen)
        pinky.draw(screen)
        inky.draw(screen)
        clyde.draw(screen)
        
        draw_misc(screen, font, score, powerup, lives, player_images)
                
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()  
            menu.handle_event(event)
        # Draw menu with A* active
        menu.draw()      
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    start_game()
