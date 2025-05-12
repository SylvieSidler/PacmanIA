import math
from Node_min_max import Node

WIDTH = 900
HEIGHT = 950

# Calcule la valeur de la case: 2 = super-gomme, 1 = gomme, 0 = vide
def pellet_value(level, x, y):
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    cx, cy = x + 23, y + 24
    val = level[int(cy // num1)][int(cx // num2)]
    if val == 2:
        return 2
    elif val == 1:
        return 1
    return 0

# Direction opposée pour éviter les allers-retours
def reverse(direction):
    return {0: 1, 1: 0, 2: 3, 3: 2}.get(direction, -1)

def get_direction(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    if abs(dx) > abs(dy):
        return 0 if dx > 0 else 1
    elif abs(dy) > 0:
        return 3 if dy > 0 else 2
    return -1

def get_state(player_x, player_y, ghost_positions):
    return (player_x, player_y, tuple(ghost_positions))

def check_collision_state(state, level):
    player_x, player_y, ghost_positions = state
    center_x = player_x + 23
    center_y = player_y + 24

    score = 0
    case = 0

    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    if 0 < player_x < 870:
        if level[int(center_y // num1)][int(center_x // num2)] == 1:
            case = 1
            score += 10
        elif level[int(center_y // num1)][int(center_x // num2)] == 2:
            case = 2
            score += 50
    return case, score

# Génère les enfants en filtrant les retours arrière
def generate_children(state, level, last_direction):
    children = []
    player_x, player_y, ghost_positions = state
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    fudge = 15

    moves = {
        0: (player_x + 2, player_y),
        1: (player_x - 2, player_y),
        2: (player_x, player_y - 2),
        3: (player_x, player_y + 2)
    }

    for direction, (new_x, new_y) in moves.items():
        if direction == reverse(last_direction):
            continue

        new_center_x = new_x + 23
        new_center_y = new_y + 24

        can_move = False
        if 0 <= new_center_x // 30 < 30:
            if direction == 0 and level[int(new_center_y // num1)][int((new_center_x + fudge) // num2)] < 3:
                can_move = True
            if direction == 1 and level[int(new_center_y // num1)][int((new_center_x - fudge) // num2)] < 3:
                can_move = True
            if direction == 2 and level[int((new_center_y - fudge) // num1)][int(new_center_x // num2)] < 3:
                can_move = True
            if direction == 3 and level[int((new_center_y + fudge) // num1)][int(new_center_x // num2)] < 3:
                can_move = True

        if can_move:
            new_state = (new_x, new_y, ghost_positions)
            children.append(Node(new_state))

    # Trie les enfants pour prioriser les super-gommes
    children.sort(key=lambda node: pellet_value(level, node.value[0], node.value[1]), reverse=True)
    return children

def move_ghosts(ghost_positions, player_x, player_y):
    new_positions = []
    for gx, gy in ghost_positions:
        move_factor = 0.5
        dx = player_x - gx
        dy = player_y - gy
        max_move = 2
        move_x = max(min(dx * move_factor, max_move), -max_move)
        move_y = max(min(dy * move_factor, max_move), -max_move)
        new_positions.append((gx + move_x, gy + move_y))
    return tuple(new_positions)

# Calcule la distance à la gomme la plus proche
def distance_to_nearest_pellet(x, y, level):
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    min_dist = float('inf')
    for i in range(len(level)):
        for j in range(len(level[i])):
            if level[i][j] in (1, 2):
                px = j * num2 + 15
                py = i * num1 + 15
                dist = math.hypot(x - px, y - py)
                min_dist = min(min_dist, dist)
    return min_dist

# Compte le nombre de gommes autour dans une zone locale
def pellet_density(x, y, level, radius=3):
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    cx, cy = int((y + 24) // num1), int((x + 23) // num2)
    count = 0
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < len(level) and 0 <= nx < len(level[0]):
                if level[ny][nx] in (1, 2):
                    count += 1
    return count

def evaluate(state, level, last_player_x, last_player_y, last_direction, powerup):
    player_x, player_y, ghost_positions = state
    score = 0
    in_danger = False

    for gx, gy in ghost_positions:
        dist = math.hypot(player_x - gx, player_y - gy)
        if not powerup:
            if dist < 150:
                score -= 20000 / (dist + 1)
            if dist < 80:
                score -= 1000
        else:
            if dist < 200:
                score += 5000 / (dist + 1)

    case, base_score = check_collision_state(state, level)
    if case == 2:
        score += 500
    elif case == 1:
        score += 100
    else:
        score -= 10

    if abs(player_x - last_player_x) < 2 and abs(player_y - last_player_y) < 2:
        score -= 300

    if last_direction != -1:
        new_direction = get_direction(last_player_x, last_player_y, player_x, player_y)
        if new_direction == last_direction:
            score += 50

    dist_pellet = distance_to_nearest_pellet(player_x, player_y, level)
    score += max(0, 300 - dist_pellet)

    # Bonus pour les zones riches en gommes
    score += pellet_density(player_x, player_y, level) * 20

    return score

def min_max(node, depth, alpha, beta, maximizingPlayer, level, player_x, player_y, last_direction, powerup):
    if depth == 0:
        return evaluate(node.value, level, player_x, player_y, last_direction, powerup)

    if maximizingPlayer:
        max_eval = -math.inf
        for child in generate_children(node.value, level, last_direction):
            px, py, ghost_pos = child.value
            ghost_pos = move_ghosts(ghost_pos, px, py) if depth % 2 == 0 else ghost_pos
            child.value = (px, py, ghost_pos)
            eval = min_max(child, depth - 1, alpha, beta, False, level, player_x, player_y, get_direction(player_x, player_y, px, py), powerup)
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = math.inf
        for child in generate_children(node.value, level, last_direction):
            px, py, ghost_pos = child.value
            ghost_pos = move_ghosts(ghost_pos, px, py) if depth % 2 == 0 else ghost_pos
            child.value = (px, py, ghost_pos)
            eval = min_max(child, depth - 1, alpha, beta, True, level, player_x, player_y, get_direction(player_x, player_y, px, py), powerup)
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval

def find_best_move(state, depth, level, player_x, player_y, last_direction, powerup):
    root = Node(state)
    best_score = -math.inf
    best_move = None

    children = generate_children(state, level, last_direction)
    if not children:
        return state

    for child in children:
        px, py, ghost_pos = child.value
        ghost_pos = move_ghosts(ghost_pos, px, py)
        child.value = (px, py, ghost_pos)
        score = min_max(child, depth - 1, -math.inf, math.inf, False, level, player_x, player_y, get_direction(player_x, player_y, px, py), powerup)
        if score > best_score or best_move is None:
            best_score = score
            best_move = child.value
        elif score == best_score:
            if pellet_value(level, child.value[0], child.value[1]) > pellet_value(level, best_move[0], best_move[1]):
                best_move = child.value

    return best_move
