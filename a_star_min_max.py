##### IMPORTÉ DE : https://github.com/plemaster01/PythonPacman 

# Build Pac-Man from Scratch in Python with PyGame!!
import copy
from board import boards
import pygame
import math

from ai_min_max import *

#------------------------Custom Imports------------------------#
from menu import Menu
#--------------------------------------------------------------#
pygame.init()

WIDTH = 900
HEIGHT = 950
screen = pygame.display.set_mode([WIDTH, HEIGHT])
# -----------------Injection menu-----------------#
menu = Menu(screen)
menu.set_active_algorithm('A* MinMax')
# ------------------------------------------------#

# Classe Node (Noeud) pour l'algorithme A*
# Stocke les informations de chaque position explorée pendant la recherche
class Node:
    """Représente un noeud dans l'arbre de recherche A* avec sa position et ses coûts"""
    def __init__(self, position, parent=None):
        self.position = position  # (row, col)
        self.parent = parent
        self.g = 0
        self.h = 0
        self.f = 0

    def __eq__(self, other):
        return self.position == other.position

# Fonction heuristique pour l'algorithme A*
# Calcule la distance et ajoute un bonus pour les pac-gommes à proximité
def heuristic(pos0, pos1, level):
    """Calcule une estimation du coût entre deux positions en favorisant les chemins avec pac-gommes"""
    # Base Manhattan distance
    base_h = abs(pos0[0] - pos1[0]) + abs(pos0[1] - pos1[1])
    
    # Count pellets in surrounding area
    pellet_bonus = 0
    search_radius = 3
    for i in range(-search_radius, search_radius + 1):
        for j in range(-search_radius, search_radius + 1):
            row = pos0[0] + i
            col = pos0[1] + j
            if 0 <= row < len(level) and 0 <= col < len(level[0]):
                if level[row][col] == 1:  # Regular pellet
                    dist_to_pellet = abs(i) + abs(j)
                    pellet_bonus += 1.0 / (dist_to_pellet + 1)  # Closer pellets worth more
    
    # Reduce base cost based on nearby pellets
    return base_h - (pellet_bonus * 0.5)  # Pellet influence factor

# Recherche des positions accessibles autour d'un point
# Vérifie les quatre directions cardinales pour trouver les déplacements possibles
def get_neighbors(position, level):
    """Renvoie les positions adjacentes accessibles sur la grille de jeu"""
    neighbors = []
    row, col = position
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for d_row, d_col in directions:
        new_row, new_col = int(row + d_row), int(col + d_col)
        if 0 <= new_row < len(level) and 0 <= new_col < len(level[0]):
            if level[new_row][new_col] < 3:  # Walkable
                neighbors.append((new_row, new_col))
    return neighbors

# Calcul du niveau de danger des fantômes
# Évalue le risque basé sur la proximité des fantômes et leur état (effrayé/normal)
def calculate_ghost_danger(position, ghosts, level, powerup=False):
    """Calcule le niveau de danger en fonction de la proximité et l'état des fantômes"""
    danger = 0
    ghost_counts = 0
    search_radius = 3
    
    row, col = position
    for ghost in ghosts:
        if ghost.dead or ghost.in_box:
            continue
            
        ghost_row = ghost.center_y // ((HEIGHT - 50) // 32)
        ghost_col = ghost.center_x // (WIDTH // 30)
        
        # Check if ghost is within search radius
        if abs(ghost_row - row) <= search_radius and abs(ghost_col - col) <= search_radius:
            dist = abs(ghost_row - row) + abs(ghost_col - col)
            if dist <= search_radius:
                ghost_counts += 1
                # Calculate base danger based on distance
                base_danger = (search_radius - dist + 1) * 2
                
                # Adjust danger based on powerup state
                if powerup and not ghost.dead and not eaten_ghost[ghost.id]:
                    # Reduce danger for vulnerable ghosts
                    base_danger *= 0.2
                elif powerup and eaten_ghost[ghost.id]:
                    # Increase danger for eaten ghosts during powerup
                    base_danger *= 1.5
                    
                danger += base_danger
                
    # Progressive danger scaling based on ghost count
    if ghost_counts > 1:
        # Less harsh scaling: 1.5^(n-1) instead of 2^(n-1)
        danger *= (1.5 ** (ghost_counts - 1))
        
    return danger

# Algorithme de recherche de chemin A*
# Trouve le chemin optimal en évitant les fantômes et en collectant les pac-gommes
# Algorithme A* de recherche de chemin
# Calcule le meilleur chemin en tenant compte des dangers et des récompenses
def astar_pathfinding(start, goal, level, ghosts, powerup=False):
    """Trouve le chemin optimal en évitant les fantômes et collectant les pac-gommes"""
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

            row, col = neighbor_node.position
            # Calculate danger cost considering powerup state
            danger_cost = calculate_ghost_danger(neighbor_pos, ghosts, level, powerup)
            
            # Increased bonus for pellets, but also consider danger
            tile_bonus = 0.5 if level[row][col] == 1 else 0
            
            # Base cost + danger penalty - pellet bonus
            neighbor_node.g = current_node.g + 1 + (danger_cost * 0.5) - tile_bonus
            neighbor_node.h = heuristic(neighbor_node.position, goal_node.position, level)
            neighbor_node.f = neighbor_node.g + neighbor_node.h


            if any(neighbor_node == node and neighbor_node.g >= node.g for node in open_list):
                continue

            open_list.append(neighbor_node)

    return []
# Détecte la présence d'un fantôme dans la direction du déplacement
# Permet l'évitement proactif des collisions avec les fantômes
def is_ghost_in_direction(current_pos, direction, ghosts, safe_distance=3):
    """Vérifie la présence d'un fantôme dans la direction spécifiée à une distance de sécurité"""
    # Conversion de la position en pixels vers la position en tuiles
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    player_row = current_pos[1] // num1
    player_col = current_pos[0] // num2
    
    # Check direction vector
    dir_vectors = {0: (0, 1), 1: (0, -1), 2: (-1, 0), 3: (1, 0)}
    check_vector = dir_vectors[direction]
    
    # Check for ghosts in direction
    for ghost in ghosts:
        if not ghost.dead:
            ghost_row = ghost.center_y // num1
            ghost_col = ghost.center_x // num2
            
            # Check if ghost is in the direction we're moving
            if (check_vector[0] != 0 and 
                abs(ghost_row - player_row) <= safe_distance and
                (ghost_col - player_col) * check_vector[1] > 0):
                return True
            if (check_vector[1] != 0 and 
                abs(ghost_col - player_col) <= safe_distance and
                (ghost_row - player_row) * check_vector[0] > 0):
                return True
    return False

pygame.init()

# Variables globales pour la recherche de chemin
pacman_pixel_path = []
PACMAN_SPEED = 2
SPEED_BOOST_FACTOR = 1.5  # Multiplicateur de vitesse de base quand des fantômes sont proches
PANIC_BOOST_FACTOR = 2.0  # Multiplicateur de vitesse élevé quand plusieurs fantômes sont proches
DANGER_RADIUS = 150  # Distance à laquelle un fantôme est considéré comme proche

# Conversion des coordonnées de tuiles en coordonnées de pixels
# Transforme le chemin de l'algorithme A* en positions réelles à l'écran
# Conversion des coordonnées de tuiles en positions réelles
# Permet de transformer les positions A* en coordonnées d'affichage
# Conversion des coordonnées de tuiles en pixels pour l'affichage
# Permet d'adapter le chemin calculé aux dimensions de l'écran
def path_to_pixel_path(tile_path, HEIGHT, WIDTH):
    """Convertit les coordonnées de tuiles en positions pixels à l'écran"""
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    pixel_path = []
    for row, col in tile_path:
        pixel_x = col * num2 + (num2 // 2) - 22
        pixel_y = row * num1 + (num1 // 2) - 22
        pixel_path.append((pixel_x, pixel_y))
    return pixel_path

# Recherche la super pac-gomme la plus proche
# Utilise une recherche locale puis globale si nécessaire
# Recherche la super pac-gomme la plus proche
# Commence par chercher localement puis étend à tout le niveau si nécessaire
def find_power_pellet(level, current_pos, search_radius=10):
    """Trouve la super pac-gomme la plus proche"""
    height = len(level)
    width = len(level[0])
    
    start_row = max(0, int(current_pos[0] - search_radius))
    end_row = min(height, int(current_pos[0] + search_radius))
    start_col = max(0, int(current_pos[1] - search_radius))
    end_col = min(width, int(current_pos[1] + search_radius))
    
    best_power = None
    min_distance = float('inf')
    
    # Local search first
    for row in range(start_row, end_row):
        for col in range(start_col, end_col):
            if level[row][col] == 2:
                distance = abs(row - current_pos[0]) + abs(col - current_pos[1])
                if distance < min_distance:
                    min_distance = distance
                    best_power = (row, col)
    
    # If no power pellet found locally, search entire board
    if best_power is None:
        for row in range(height):
            for col in range(width):
                if level[row][col] == 2:
                    distance = abs(row - current_pos[0]) + abs(col - current_pos[1])
                    if distance < min_distance:
                        min_distance = distance
                        best_power = (row, col)
    
    return best_power

# Trouve le fantôme vulnérable le plus proche
# Utilisé quand Pac-Man est en mode super-puissance
# Trouve le fantôme vulnérable le plus proche 
# Permet de cibler les fantômes mangeables pendant le mode super-puissance
def find_closest_ghost(ghosts, current_pos, num1=((HEIGHT - 50) // 32), num2=(WIDTH // 30)):
    """Trouve le fantôme vulnérable le plus proche"""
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

# Trouve la pac-gomme normale la plus proche
# Utilise une recherche locale puis globale si nécessaire
def find_closest_pellet(level, current_pos):
    """Trouve la pac-gomme normale la plus proche"""
    height = len(level)
    width = len(level[0])
    search_radius = 10
    
    start_row = max(0, int(current_pos[0] - search_radius))
    end_row = min(height, int(current_pos[0] + search_radius))
    start_col = max(0, int(current_pos[1] - search_radius))
    end_col = min(width, int(current_pos[1] + search_radius))
    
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

# Détermine la cible prioritaire pour Pac-Man
# Choisit entre fantômes, pac-gommes et super pac-gommes selon la situation
def find_priority_target(level, current_pos, ghosts, powerup):
    """Détermine la cible prioritaire selon l'état du jeu et optimise la collecte de pac-gommes"""
    if not any(cell in (1, 2) for row in level for cell in row):
        return None  # No pellets left
        
    if powerup:
        # During powerup, prioritize closest vulnerable ghost
        ghost_target = find_closest_ghost(ghosts, current_pos)
        if ghost_target:
            return ghost_target
            
    # Look for power pellets if ghosts are nearby
    if any(is_ghost_nearby(ghost, current_pos, danger_radius=5) for ghost in ghosts):
        power_target = find_power_pellet(level, current_pos)
        if power_target:
            return power_target
    
    # Look for pellet clusters
    pellet_cluster = find_densest_pellet_cluster(level, current_pos)
    if pellet_cluster:
        return pellet_cluster
        
    # Fallback to nearest regular pellet
    return find_closest_pellet(level, current_pos)

# Trouve la zone avec la plus grande concentration de pac-gommes
# Permet une collecte plus efficace des pac-gommes en ciblant les zones denses
def find_densest_pellet_cluster(level, current_pos, search_radius=5):
    """Trouve le centre du groupe de pac-gommes le plus dense"""
    best_pos = None
    max_density = 0
    
    for row in range(max(0, int(current_pos[0] - search_radius)), 
                    min(len(level), int(current_pos[0] + search_radius + 1))):
        for col in range(max(0, int(current_pos[1] - search_radius)),
                        min(len(level[0]), int(current_pos[1] + search_radius + 1))):
            if level[row][col] == 1:  # Regular pellet
                density = count_nearby_pellets(level, (row, col), 3)
                if density > max_density:
                    max_density = density
                    best_pos = (row, col)
                    
    return best_pos

# Compte le nombre de pac-gommes dans un rayon donné
# Utilisé pour identifier les zones riches en pac-gommes
def count_nearby_pellets(level, pos, radius):
    """Compte les pac-gommes dans un rayon autour d'une position"""
    count = 0
    for i in range(-radius, radius + 1):
        for j in range(-radius, radius + 1):
            row = pos[0] + i
            col = pos[1] + j
            if (0 <= row < len(level) and 0 <= col < len(level[0]) 
                and level[row][col] == 1):
                count += 1
    return count

# Vérifie si un fantôme est à proximité dangereuse du joueur
# Utilisé pour l'évitement proactif des fantômes
def is_ghost_nearby(ghost, pos, danger_radius):
    """Vérifie si un fantôme est dans le rayon de danger"""
    ghost_row = ghost.center_y // ((HEIGHT - 50) // 32)
    ghost_col = ghost.center_x // (WIDTH // 30)
    dist = abs(pos[0] - ghost_row) + abs(pos[1] - ghost_col)
    return dist <= danger_radius

# Gestion du mouvement autonome de Pac-Man
# Implémente l'intelligence artificielle du déplacement
def autonomous_pacman_move(player_x, player_y, level, HEIGHT, WIDTH, ghosts):
    """Calcule et exécute le prochain mouvement autonome de Pac-Man en utilisant l'algorithme A*"""
    global pacman_pixel_path, powerup

    if not hasattr(autonomous_pacman_move, 'current_direction'):
        autonomous_pacman_move.current_direction = 0
    if not hasattr(autonomous_pacman_move, 'last_target_tile'):
        autonomous_pacman_move.last_target_tile = None
    if not hasattr(autonomous_pacman_move, 'repath_counter'):
        autonomous_pacman_move.repath_counter = 0

    # Constants
    REPTHRESH = 30  # Frames until forced re-path
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    center_x = player_x + 23
    center_y = player_y + 24
    player_row = int(center_y // num1)
    player_col = int(center_x // num2)

    # Identify current target
    target = find_priority_target(level, (player_row, player_col), ghosts, powerup)

    # Get tile position of current target
    if target:
        current_target_tile = target
    else:
        current_target_tile = None

    need_repath = False

    # Recalculate if:
    # 1. Path is empty
    # 2. Target tile changed (e.g., ghost moved)
    # 3. Enough frames passed since last path
    if not pacman_pixel_path:
        need_repath = True
    elif autonomous_pacman_move.last_target_tile != current_target_tile:
        need_repath = True
    elif autonomous_pacman_move.repath_counter >= REPTHRESH:
        need_repath = True

    if need_repath and current_target_tile:
        tile_path = astar_pathfinding((player_row, player_col), current_target_tile, level, ghosts, powerup)
        if tile_path:
            pacman_pixel_path = path_to_pixel_path(tile_path, HEIGHT, WIDTH)
            autonomous_pacman_move.last_target_tile = current_target_tile
            autonomous_pacman_move.repath_counter = 0
    else:
        autonomous_pacman_move.repath_counter += 1


    # Follow path if available
    if pacman_pixel_path:
        # First check for ghosts before any movement
        if is_ghost_in_direction((player_x, player_y), 
                               autonomous_pacman_move.current_direction,
                               ghosts):
            # Get opposite direction and move immediately
            reverse_dir = {0: 1, 1: 0, 2: 3, 3: 2}[autonomous_pacman_move.current_direction]
            
            # Immediately move in opposite direction
            # Calculate ghost proximity and density for emergency escape
            nearby_ghosts = sum(1 for ghost in ghosts if (
                not ghost.dead and 
                abs(ghost.center_x - player_x) < DANGER_RADIUS and 
                abs(ghost.center_y - player_y) < DANGER_RADIUS
            ))
            
            # Dynamic speed calculation based on threat level
            if nearby_ghosts >= 3:
                escape_speed = PACMAN_SPEED * PANIC_BOOST_FACTOR  # Maximum speed when surrounded
            elif nearby_ghosts >= 1:
                escape_speed = PACMAN_SPEED * SPEED_BOOST_FACTOR  # Medium speed boost with fewer ghosts
            else:
                escape_speed = PACMAN_SPEED  # Normal speed when safe
            
            if reverse_dir == 0:  # RIGHT
                player_x += escape_speed
            elif reverse_dir == 1:  # LEFT
                player_x -= escape_speed
            elif reverse_dir == 2:  # UP
                player_y -= escape_speed
            else:  # DOWN
                player_y += escape_speed
                
            # Update direction and clear path
            autonomous_pacman_move.current_direction = reverse_dir
            pacman_pixel_path = []
            
            # Handle wraparound
            if player_x > 900:
                player_x = -47
            elif player_x < -50:
                player_x = 897
                
            return player_x, player_y, autonomous_pacman_move.current_direction
            
        # If no ghost detected, continue with normal path following
        target_x, target_y = pacman_pixel_path[0]
        dx, dy = target_x - player_x, target_y - player_y

        if abs(dx) > abs(dy):
            autonomous_pacman_move.current_direction = 0 if dx > 0 else 1
        else:
            autonomous_pacman_move.current_direction = 3 if dy > 0 else 2

        if abs(dx) <= PACMAN_SPEED and abs(dy) <= PACMAN_SPEED:
            player_x, player_y = target_x, target_y
            pacman_pixel_path.pop(0)
        else:
            # Calculate ghost proximity and density for normal movement
            nearby_ghosts = sum(1 for ghost in ghosts if (
                not ghost.dead and 
                abs(ghost.center_x - player_x) < DANGER_RADIUS and 
                abs(ghost.center_y - player_y) < DANGER_RADIUS
            ))
            
            # Dynamic speed calculation
            if nearby_ghosts >= 3:
                current_speed = PACMAN_SPEED * PANIC_BOOST_FACTOR  # Maximum speed when surrounded
            elif nearby_ghosts >= 1:
                current_speed = PACMAN_SPEED * SPEED_BOOST_FACTOR  # Medium speed boost with fewer ghosts
            else:
                current_speed = PACMAN_SPEED  # Normal speed when safe
            
            if dx != 0:
                player_x += current_speed if dx > 0 else -current_speed
            if dy != 0:
                player_y += current_speed if dy > 0 else -current_speed

        if player_x > 900:
            player_x = -47
        elif player_x < -50:
            player_x = 897

    return player_x, player_y, autonomous_pacman_move.current_direction


# -----------------Injection menu-----------------#
menu = Menu(screen)
# ------------------------------------------------#
timer = pygame.time.Clock()
fps = 60
font = pygame.font.Font('freesansbold.ttf', 20)
level = copy.deepcopy(boards)
color = 'blue'
PI = math.pi
player_images = []
for i in range(1, 5):
    player_images.append(pygame.transform.scale(pygame.image.load(f'assets/player_images/{i}.png'), (45, 45)))
blinky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/red.png'), (45, 45))
pinky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/pink.png'), (45, 45))
inky_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/blue.png'), (45, 45))
clyde_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/orange.png'), (45, 45))
spooked_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/powerup.png'), (45, 45))
dead_img = pygame.transform.scale(pygame.image.load(f'assets/ghost_images/dead.png'), (45, 45))
player_x = 450
player_y = 663
direction = 0
blinky_x = 56
blinky_y = 58
blinky_direction = 0
inky_x = 440
inky_y = 388
inky_direction = 2
pinky_x = 440
pinky_y = 438
pinky_direction = 2
clyde_x = 440
clyde_y = 438
clyde_direction = 2
counter = 0
flicker = False
# R, L, U, D
turns_allowed = [False, False, False, False]
player_speed = 2
score = 0
powerup = False
power_counter = 0
eaten_ghost = [False, False, False, False]
targets = [(player_x, player_y), (player_x, player_y), (player_x, player_y), (player_x, player_y)]
blinky_dead = False
inky_dead = False
clyde_dead = False
pinky_dead = False
blinky_box = False
inky_box = False
clyde_box = False
pinky_box = False
moving = False
ghost_speeds = [2, 2, 2, 2]
startup_counter = 0
lives = 3
game_over = False
game_won = False
game_start_time = pygame.time.get_ticks()  # Initialize game timer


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
        if 0 < int(self.center_x // 30) < 29:
            if level[int((self.center_y - num3) // num1)][int(int(self.center_x // num2))] == 9:
                self.turns[2] = True
            if level[int(self.center_y // num1)][int((self.center_x - num3) // num2)] < 3 \
                    or (level[int(self.center_y // num1)][int((self.center_x - num3) // num2)] == 9 and (
                    self.in_box or self.dead)):
                self.turns[1] = True
            if level[int(self.center_y // num1)][int((self.center_x + num3) // num2)] < 3 \
                    or (level[int(self.center_y // num1)][int((self.center_x + num3) // num2)] == 9 and (
                    self.in_box or self.dead)):
                self.turns[0] = True
            if level[int((self.center_y + num3) // num1)][int(self.center_x // num2)] < 3 \
                    or (level[int((self.center_y + num3) // num1)][int(self.center_x // num2)] == 9 and (
                    self.in_box or self.dead)):
                self.turns[3] = True
            if level[int((self.center_y - num3) // num1)][int(self.center_x // num2)] < 3 \
                    or (level[int((self.center_y - num3) // num1)][int(self.center_x // num2)] == 9 and (
                    self.in_box or self.dead)):
                self.turns[2] = True

            if self.direction == 2 or self.direction == 3:
                if 12 <= self.center_x % num2 <= 18:
                    if level[int((self.center_y + num3) // num1)][int(self.center_x // num2)] < 3 \
                            or (level[int((self.center_y + num3) // num1)][int(self.center_x // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[3] = True
                    if level[int((self.center_y - num3) // num1)][int(self.center_x // num2)] < 3 \
                            or (level[int((self.center_y - num3) // num1)][int(self.center_x // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[2] = True
                if 12 <= self.center_y % num1 <= 18:
                    if level[int(self.center_y // num1)][int((self.center_x - num2) // num2)] < 3 \
                            or (level[int(self.center_y // num1)][int((self.center_x - num2) // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[1] = True
                    if level[int(self.center_y // num1)][int((self.center_x + num2) // num2)] < 3 \
                            or (level[int(self.center_y // num1)][int((self.center_x + num2) // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[0] = True

            if self.direction == 0 or self.direction == 1:
                if 12 <= self.center_x % num2 <= 18:
                    if level[int((self.center_y + num3) // num1)][int(self.center_x // num2)] < 3 \
                            or (level[int((self.center_y + num3) // num1)][int(self.center_x // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[3] = True
                    if level[int((self.center_y - num3) // num1)][int(self.center_x // num2)] < 3 \
                            or (level[int((self.center_y - num3) // num1)][int(self.center_x // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[2] = True
                if 12 <= self.center_y % num1 <= 18:
                    if level[int(self.center_y // num1)][int((self.center_x - num3) // num2)] < 3 \
                            or (level[int(self.center_y // num1)][int((self.center_x - num3) // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[1] = True
                    if level[int(self.center_y // num1)][int((self.center_x + num3) // num2)] < 3 \
                            or (level[int(self.center_y // num1)][int((self.center_x + num3) // num2)] == 9 and (
                            self.in_box or self.dead)):
                        self.turns[0] = True
        else:
            self.turns[0] = True
            self.turns[1] = True
        if 350 < self.x_pos < 550 and 370 < self.y_pos < 480:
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

## MODIFS : ajout de la fonction pause et newGame

def pause():
    pause = True
    while pause:
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if (event.key == pygame.K_PAUSE or event.key == pygame.K_p or event.key == pygame.K_SPACE) :
                    pause = False
                if event.key == pygame.K_ESCAPE:
                    return 1
                if event.key == pygame.K_RETURN:
                    return 2
        pygame.display.flip()
    return 0
    
def newGame() :
    global pacman_pixel_path, game_start_time
    game_start_time = pygame.time.get_ticks()  # Reset timer for new game
    powerup = False
    power_counter = 0
    startup_counter = 0
    player_x = 450
    player_y = 663
    direction = 0
    direction_command = 0
    
    # Nettotie le chemin de pacman a chaque fois qu'on relance le jeu
    if hasattr(autonomous_pacman_move, 'current_direction'): delattr(autonomous_pacman_move, 'current_direction')
    pacman_pixel_path = []
    
    blinky_x = 56
    blinky_y = 58
    blinky_direction = 0
    inky_x = 440
    inky_y = 388
    inky_direction = 2
    pinky_x = 440
    pinky_y = 438
    pinky_direction = 2
    clyde_x = 440
    clyde_y = 438
    clyde_direction = 2
    eaten_ghost = [False, False, False, False]
    blinky_dead = False
    inky_dead = False
    clyde_dead = False
    pinky_dead = False
    score = 0
    lives = 3
    level = copy.deepcopy(boards)
    game_over = False
    game_won = False
    return powerup, power_counter, lives, startup_counter, player_x, player_y, direction, direction_command, blinky_x, blinky_y, blinky_direction, inky_x, inky_y, inky_direction, pinky_x, pinky_y, pinky_direction, clyde_x, clyde_y, clyde_direction, eaten_ghost, blinky_dead, inky_dead, clyde_dead, pinky_dead, score, lives, level, game_over, game_won

## FIN MODIFS

def draw_misc():
    # Calculate elapsed time
    if game_start_time is not None:
        current_time = pygame.time.get_ticks()
        elapsed_time = (current_time - game_start_time) // 1000
        minutes = elapsed_time // 60
        seconds = elapsed_time % 60
    else:
        minutes = seconds = 0

    # Draw score and timer
    score_text = font.render(f'Score: {score}', True, 'white')
    time_text = font.render(f'Time: {minutes:02d}:{seconds:02d}', True, 'white')
    screen.blit(score_text, (10, 920))
    screen.blit(time_text, (300, 920))
    
    if powerup:
        pygame.draw.circle(screen, 'blue', (140, 930), 15)
    for i in range(lives):
        screen.blit(pygame.transform.scale(player_images[0], (30, 30)), (650 + i * 40, 915))
    if game_over:
        pygame.draw.rect(screen, 'white', [50, 200, 800, 300],0, 10)
        pygame.draw.rect(screen, 'dark gray', [70, 220, 760, 260], 0, 10)
        gameover_text = font.render(f'Game over! Score: {score}', True, 'red')
        time_text = font.render(f'Time: {minutes:02d}:{seconds:02d}', True, 'red')
        restart_text = font.render('Pause or Return to restart!', True, 'red')
        screen.blit(gameover_text, (100, 260))
        screen.blit(time_text, (100, 300))
        screen.blit(restart_text, (100, 340))
    if game_won:
        pygame.draw.rect(screen, 'white', [50, 200, 800, 300],0, 10)
        pygame.draw.rect(screen, 'dark gray', [70, 220, 760, 260], 0, 10)
        victory_text = font.render(f'Victory! Score: {score}', True, 'green')
        time_text = font.render(f'Time: {minutes:02d}:{seconds:02d}', True, 'green')
        restart_text = font.render('Pause or Return to restart!', True, 'green')
        screen.blit(victory_text, (100, 260))
        screen.blit(time_text, (100, 300))
        screen.blit(restart_text, (100, 340))


def check_collisions(scor, power, power_count, eaten_ghosts):
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    if 0 < player_x < 870:
        if level[int(center_y // num1)][int(center_x // num2)] == 1:
            level[int(center_y // num1)][int(center_x // num2)] = 0
            scor += 10
        if level[int(center_y // num1)][int(center_x // num2)] == 2:
            level[int(center_y // num1)][int(center_x // num2)] = 0
            scor += 50
            power = True
            power_count = 0
            eaten_ghosts = [False, False, False, False]
    return scor, power, power_count, eaten_ghosts


def draw_board():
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


def draw_player():
    # 0-RIGHT, 1-LEFT, 2-UP, 3-DOWN
    if direction == 0:
        screen.blit(player_images[counter // 5], (player_x, player_y))
    elif direction == 1:
        screen.blit(pygame.transform.flip(player_images[counter // 5], True, False), (player_x, player_y))
    elif direction == 2:
        screen.blit(pygame.transform.rotate(player_images[counter // 5], 90), (player_x, player_y))
    elif direction == 3:
        screen.blit(pygame.transform.rotate(player_images[counter // 5], 270), (player_x, player_y))


def check_position(centerx, centery):
    turns = [False, False, False, False]
    num1 = (HEIGHT - 50) // 32
    num2 = (WIDTH // 30)
    num3 = 15
    # check collisions based on center x and center y of player +/- fudge number
    if int(centerx // 30) < 29:
        if direction == 0:
            if level[int(centery // num1)][int((centerx - num3) // num2)] < 3:
                turns[1] = True
        if direction == 1:
            if level[int(centery // num1)][int((centerx + num3) // num2)] < 3:
                turns[0] = True
        if direction == 2:
            if level[int((centery + num3) // num1)][int(centerx // num2)] < 3:
                turns[3] = True
        if direction == 3:
            if level[int((centery - num3) // num1)][int(centerx // num2)] < 3:
                turns[2] = True

        if direction == 2 or direction == 3:
            if 12 <= centerx % num2 <= 18:
                if level[int((centery + num3) // num1)][int(centerx // num2)] < 3:
                    turns[3] = True
                if level[int((centery - num3) // num1)][int(centerx // num2)] < 3:
                    turns[2] = True
            if 12 <= centery % num1 <= 18:
                if level[int(centery // num1)][int((centerx - num2) // num2)] < 3:
                    turns[1] = True
                if level[int(centery // num1)][int((centerx + num2) // num2)] < 3:
                    turns[0] = True
        if direction == 0 or direction == 1:
            if 12 <= centerx % num2 <= 18:
                if level[int((centery + num3) // num1)][int(centerx // num2)] < 3:
                    turns[3] = True
                if level[int((centery - num3) // num1)][int(centerx // num2)] < 3:
                    turns[2] = True
            if 12 <= centery % num1 <= 18:
                if level[int(centery // num1)][int((centerx - num3) // num2)] < 3:
                    turns[1] = True
                if level[int(centery // num1)][int((centerx + num3) // num2)] < 3:
                    turns[0] = True
    else:
        turns[0] = True
        turns[1] = True

    return turns


def move_player(play_x, play_y):
    # r, l, u, d
    if direction == 0 and turns_allowed[0]:
        play_x += player_speed
    elif direction == 1 and turns_allowed[1]:
        play_x -= player_speed
    if direction == 2 and turns_allowed[2]:
        play_y -= player_speed
    elif direction == 3 and turns_allowed[3]:
        play_y += player_speed
    return play_x, play_y


# Calcule les cibles pour chaque fantôme
# Détermine où les fantômes devraient se diriger selon leur comportement
def get_targets(blink_x, blink_y, ink_x, ink_y, pink_x, pink_y, clyd_x, clyd_y):
    if player_x < 450:
        runaway_x = 900
    else:
        runaway_x = 0
    if player_y < 450:
        runaway_y = 900
    else:
        runaway_y = 0
    return_target = (380, 400)
    if powerup:
        if not blinky.dead and not eaten_ghost[0]:
            blink_target = (runaway_x, runaway_y)
        elif not blinky.dead and eaten_ghost[0]:
            if 340 < blink_x < 560 and 340 < blink_y < 500:
                blink_target = (400, 100)
            else:
                blink_target = (player_x, player_y)
        else:
            blink_target = return_target
        if not inky.dead and not eaten_ghost[1]:
            ink_target = (runaway_x, player_y)
        elif not inky.dead and eaten_ghost[1]:
            if 340 < ink_x < 560 and 340 < ink_y < 500:
                ink_target = (400, 100)
            else:
                ink_target = (player_x, player_y)
        else:
            ink_target = return_target
        if not pinky.dead:
            pink_target = (player_x, runaway_y)
        elif not pinky.dead and eaten_ghost[2]:
            if 340 < pink_x < 560 and 340 < pink_y < 500:
                pink_target = (400, 100)
            else:
                pink_target = (player_x, player_y)
        else:
            pink_target = return_target
        if not clyde.dead and not eaten_ghost[3]:
            clyd_target = (450, 450)
        elif not clyde.dead and eaten_ghost[3]:
            if 340 < clyd_x < 560 and 340 < clyd_y < 500:
                clyd_target = (400, 100)
            else:
                clyd_target = (player_x, player_y)
        else:
            clyd_target = return_target
    else:
        if not blinky.dead:
            if 340 < blink_x < 560 and 340 < blink_y < 500:
                blink_target = (400, 100)
            else:
                blink_target = (player_x, player_y)
        else:
            blink_target = return_target
        if not inky.dead:
            if 340 < ink_x < 560 and 340 < ink_y < 500:
                ink_target = (400, 100)
            else:
                ink_target = (player_x, player_y)
        else:
            ink_target = return_target
        if not pinky.dead:
            if 340 < pink_x < 560 and 340 < pink_y < 500:
                pink_target = (400, 100)
            else:
                pink_target = (player_x, player_y)
        else:
            pink_target = return_target
        if not clyde.dead:
            if 340 < clyd_x < 560 and 340 < clyd_y < 500:
                clyd_target = (400, 100)
            else:
                clyd_target = (player_x, player_y)
        else:
            clyd_target = return_target
    return [blink_target, ink_target, pink_target, clyd_target]


run = True
while run:
    menu.set_active_algorithm('A* MinMax')
    timer.tick(fps)
    if counter < 19:
        counter += 1
        if counter > 3:
            flicker = False
    else:
        counter = 0
        flicker = True
    if powerup and power_counter < 600:
        power_counter += 1
    elif powerup and power_counter >= 600:
        power_counter = 0
        powerup = False
        eaten_ghost = [False, False, False, False]
    if startup_counter < 180 and not game_over and not game_won:
        moving = False
        startup_counter += 1
    else:
        moving = True

    screen.fill('black')
    draw_board()
    center_x = player_x + 23
    center_y = player_y + 24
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
    if blinky_dead:
        ghost_speeds[0] = 4
    if inky_dead:
        ghost_speeds[1] = 4
    if pinky_dead:
        ghost_speeds[2] = 4
    if clyde_dead:
        ghost_speeds[3] = 4

    game_won = True
    for i in range(len(level)):
        if 1 in level[i] or 2 in level[i]:
            game_won = False

    player_circle = pygame.draw.circle(screen, 'black', (center_x, center_y), 20, 2)
    draw_player()
    blinky = Ghost(blinky_x, blinky_y, targets[0], ghost_speeds[0], blinky_img, blinky_direction, blinky_dead,
                   blinky_box, 0)
    inky = Ghost(inky_x, inky_y, targets[1], ghost_speeds[1], inky_img, inky_direction, inky_dead,
                 inky_box, 1)
    pinky = Ghost(pinky_x, pinky_y, targets[2], ghost_speeds[2], pinky_img, pinky_direction, pinky_dead,
                  pinky_box, 2)
    clyde = Ghost(clyde_x, clyde_y, targets[3], ghost_speeds[3], clyde_img, clyde_direction, clyde_dead,
                  clyde_box, 3)
    draw_misc()
    targets = get_targets(blinky_x, blinky_y, inky_x, inky_y, pinky_x, pinky_y, clyde_x, clyde_y)

    turns_allowed = check_position(center_x, center_y)
    if moving:
        # Move Pacman using A* pathfinding
        ghosts = [blinky, inky, pinky, clyde]
        ghost_pos = []
        for ghost in ghosts:
            gx = ghost.x_pos
            gy = ghost.y_pos
            ghost_pos.append((gx,gy))

        for gx, gy in ghost_pos :
            dist = math.hypot(player_x - gx, player_y - gy)
            if dist < 200 :
                print("MIN-MAX")
                state = player_x, player_y, ghost_pos
                direction = find_best_move(state, 7, level, player_x, player_y, autonomous_pacman_move.current_direction, powerup)
                        
                
            
            else :
                print("A*")
                player_x, player_y, direction = autonomous_pacman_move(player_x, player_y, level, HEIGHT, WIDTH, ghosts)
        
        # Move ghosts
        if not blinky_dead and not blinky.in_box:
            blinky_x, blinky_y, blinky_direction = blinky.move_blinky()
        else:
            blinky_x, blinky_y, blinky_direction = blinky.move_clyde()
        if not pinky_dead and not pinky.in_box:
            pinky_x, pinky_y, pinky_direction = pinky.move_pinky()
        else:
            pinky_x, pinky_y, pinky_direction = pinky.move_clyde()
        if not inky_dead and not inky.in_box:
            inky_x, inky_y, inky_direction = inky.move_inky()
        else:
            inky_x, inky_y, inky_direction = inky.move_clyde()
        clyde_x, clyde_y, clyde_direction = clyde.move_clyde()
    score, powerup, power_counter, eaten_ghost = check_collisions(score, powerup, power_counter, eaten_ghost)
    # add to if not powerup to check if eaten ghosts
    if not powerup:
        if (player_circle.colliderect(blinky.rect) and not blinky.dead) or \
                (player_circle.colliderect(inky.rect) and not inky.dead) or \
                (player_circle.colliderect(pinky.rect) and not pinky.dead) or \
                (player_circle.colliderect(clyde.rect) and not clyde.dead):
            if lives > 0:
                lives -= 1
                startup_counter = 0
                powerup = False
                power_counter = 0
                player_x = 450
                player_y = 663
                direction = 0
                direction_command = 0
                
                # Reset pathfinding state
                pacman_pixel_path = []
                if hasattr(autonomous_pacman_move, 'current_direction'):
                    delattr(autonomous_pacman_move, 'current_direction')
                
                # Force ghosts back to starting positions
                blinky_x = 56
                blinky_y = 58
                blinky_direction = 0
                inky_x = 440
                inky_y = 388
                inky_direction = 2
                pinky_x = 440
                pinky_y = 438
                pinky_direction = 2
                clyde_x = 440
                clyde_y = 438
                clyde_direction = 2
                eaten_ghost = [False, False, False, False]
                blinky_dead = False
                inky_dead = False
                clyde_dead = False
                pinky_dead = False
            else:
                game_over = True
                moving = False
                startup_counter = 0
    if powerup and player_circle.colliderect(blinky.rect) and eaten_ghost[0] and not blinky.dead:
        if lives > 0:
            powerup = False
            power_counter = 0
            lives -= 1
            startup_counter = 0
            player_x = 450
            player_y = 663
            direction = 0
            direction_command = 0
            
            # Reset pathfinding state
            pacman_pixel_path = []
            if hasattr(autonomous_pacman_move, 'current_direction'):
                delattr(autonomous_pacman_move, 'current_direction')
            
            blinky_x = 56
            blinky_y = 58
            blinky_direction = 0
            inky_x = 440
            inky_y = 388
            inky_direction = 2
            pinky_x = 440
            pinky_y = 438
            pinky_direction = 2
            clyde_x = 440
            clyde_y = 438
            clyde_direction = 2
            eaten_ghost = [False, False, False, False]
            blinky_dead = False
            inky_dead = False
            clyde_dead = False
            pinky_dead = False
        else:
            game_over = True
            moving = False
            startup_counter = 0
    if powerup and player_circle.colliderect(inky.rect) and eaten_ghost[1] and not inky.dead:
        if lives > 0:
            powerup = False
            power_counter = 0
            lives -= 1
            startup_counter = 0
            player_x = 450
            player_y = 663
            direction = 0
            direction_command = 0
            
            # Reset pathfinding state
            pacman_pixel_path = []
            if hasattr(autonomous_pacman_move, 'current_direction'):
                delattr(autonomous_pacman_move, 'current_direction')
            
            # Force ghosts back to starting positions
            blinky_x = 56
            blinky_y = 58
            blinky_direction = 0
            inky_x = 440
            inky_y = 388
            inky_direction = 2
            pinky_x = 440
            pinky_y = 438
            pinky_direction = 2
            clyde_x = 440
            clyde_y = 438
            clyde_direction = 2
            eaten_ghost = [False, False, False, False]
            blinky_dead = False
            inky_dead = False
            clyde_dead = False
            pinky_dead = False
        else:
            game_over = True
            moving = False
            startup_counter = 0
    if powerup and player_circle.colliderect(pinky.rect) and eaten_ghost[2] and not pinky.dead:
        if lives > 0:
            powerup = False
            power_counter = 0
            lives -= 1
            startup_counter = 0
            player_x = 450
            player_y = 663
            direction = 0
            direction_command = 0
            
            # Reset pathfinding state
            pacman_pixel_path = []
            if hasattr(autonomous_pacman_move, 'current_direction'):
                delattr(autonomous_pacman_move, 'current_direction')
            
            # Force ghosts back to starting positions
            blinky_x = 56
            blinky_y = 58
            blinky_direction = 0
            inky_x = 440
            inky_y = 388
            inky_direction = 2
            pinky_x = 440
            pinky_y = 438
            pinky_direction = 2
            clyde_x = 440
            clyde_y = 438
            clyde_direction = 2
            eaten_ghost = [False, False, False, False]
            blinky_dead = False
            inky_dead = False
            clyde_dead = False
            pinky_dead = False
        else:
            game_over = True
            moving = False
            startup_counter = 0
    if powerup and player_circle.colliderect(clyde.rect) and eaten_ghost[3] and not clyde.dead:
        if lives > 0:
            powerup = False
            power_counter = 0
            lives -= 1
            startup_counter = 0
            player_x = 450
            player_y = 663
            direction = 0
            direction_command = 0
            
            # Reset pathfinding state
            pacman_pixel_path = []
            if hasattr(autonomous_pacman_move, 'current_direction'):
                delattr(autonomous_pacman_move, 'current_direction')
            
            # Force ghosts back to starting positions
            blinky_x = 56
            blinky_y = 58
            blinky_direction = 0
            inky_x = 440
            inky_y = 388
            inky_direction = 2
            pinky_x = 440
            pinky_y = 438
            pinky_direction = 2
            clyde_x = 440
            clyde_y = 438
            clyde_direction = 2
            eaten_ghost = [False, False, False, False]
            blinky_dead = False
            inky_dead = False
            clyde_dead = False
            pinky_dead = False
        else:
            game_over = True
            moving = False
            startup_counter = 0
    if powerup and player_circle.colliderect(blinky.rect) and not blinky.dead and not eaten_ghost[0]:
        blinky_dead = True
        eaten_ghost[0] = True
        score += (2 ** eaten_ghost.count(True)) * 100
    if powerup and player_circle.colliderect(inky.rect) and not inky.dead and not eaten_ghost[1]:
        inky_dead = True
        eaten_ghost[1] = True
        score += (2 ** eaten_ghost.count(True)) * 100
    if powerup and player_circle.colliderect(pinky.rect) and not pinky.dead and not eaten_ghost[2]:
        pinky_dead = True
        eaten_ghost[2] = True
        score += (2 ** eaten_ghost.count(True)) * 100
    if powerup and player_circle.colliderect(clyde.rect) and not clyde.dead and not eaten_ghost[3]:
        clyde_dead = True
        eaten_ghost[3] = True
        score += (2 ** eaten_ghost.count(True)) * 100

## MODIFS : pause quand fin du jeu

    if (game_over or game_won) :
        draw_misc()
        run = not pause() 
        powerup, power_counter, lives, startup_counter, player_x, player_y, direction, direction_command, blinky_x, blinky_y, blinky_direction, inky_x, inky_y, inky_direction, pinky_x, pinky_y, pinky_direction, clyde_x, clyde_y, clyde_direction, eaten_ghost, blinky_dead, inky_dead, clyde_dead, pinky_dead, score, lives, level, game_over, game_won = newGame()

## FIN MODIFS

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN:
            # Only keep pause and quit controls
            if not (game_over or game_won) and (event.key == pygame.K_PAUSE or event.key == pygame.K_p or event.key == pygame.K_SPACE):
                run = not pause()
            if event.key == pygame.K_ESCAPE:
                run = False

    if player_x > 900:
        player_x = -47
    elif player_x < -50:
        player_x = 897

    if blinky.in_box and blinky_dead:
        blinky_dead = False
    if inky.in_box and inky_dead:
        inky_dead = False
    if pinky.in_box and pinky_dead:
        pinky_dead = False
    if clyde.in_box and clyde_dead:
        clyde_dead = False
#------------------Injection Menu------------------#
    menu.handle_event(event)
    menu.draw()
    # Code pour modifer les fenêtres qui doivent s'ouvrir / fermer
    if menu.should_launch_astar():  # A* (restart)
        pygame.quit()
        import a_star
        a_star.start_game()
        run = True
    if menu.should_launch_ucs():  # Dijkstra UCS
        print("\nLaunching UCS...\n")
        pygame.quit()
        import UCSpacman
        UCSpacman.start_game()
        run = True
    if menu.should_launch_minmax():  # MinMax AI
        print("\nLaunching MinMax...\n") 
        pygame.quit()
        import pacman_min_max
        pacman_min_max.start_game()
        run = True
    if menu.should_launch_a_star_minmax(): # MinMax AI
        print("\nLaunching A*_MinMax...\n")
        pygame.quit()
        import a_star_min_max
        a_star_min_max.start_game()
        run = True  
#--------------------------------------------------#
    pygame.display.flip()
pygame.quit()
