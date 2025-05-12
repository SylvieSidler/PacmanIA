import math
from Node_min_max import Node
import copy

WIDTH = 900
HEIGHT = 950

def check_collision_state(state, level) :
    player_x, player_y, ghost_positions = state
    center_x = player_x + 23
    center_y = player_y + 24
    new_level = copy.deepcopy(level)

    score = 0
    case = 0

    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    if 0 < player_x < 870 :
        if level[center_y // num1][center_x // num2] == 1 :
            new_level[center_y //num1][center_x // num2] = 0
            score += 10
            case = 1
        if level[center_y // num1][center_x // num2] == 2 :
            new_level[center_y //num1][center_x // num2] = 0
            score += 50
            case = 2
    return case, score, new_level

def get_state(player_x, player_y, ghost_positions):
    return (player_x, player_y, tuple(ghost_positions))

def generate_children(state, level):
    children = []
    player_x, player_y, ghost_positions = state
    num1 = (950 - 50) // 32
    num2 = 900 // 30
    fudge = 15

    moves = {
        0: (player_x + 2, player_y),
        1: (player_x - 2, player_y),
        2: (player_x, player_y - 2),
        3: (player_x, player_y + 2)  
    }

    for direction, (new_x, new_y) in moves.items():
        new_center_x = new_x + 23
        new_center_y = new_y + 24

        can_move = False
        if 0 <= new_center_x // 30 < 30:
            if direction == 0:
                if level[new_center_y // num1][(new_center_x + fudge) // num2] < 3:
                    can_move = True
            if direction == 1:
                if level[new_center_y // num1][(new_center_x - fudge) // num2] < 3:
                    can_move = True
            if direction == 2:
                if level[(new_center_y - fudge) // num1][new_center_x // num2] < 3:
                    can_move = True
            if direction == 3:
                if level[(new_center_y + fudge) // num1][new_center_x // num2] < 3:
                    can_move = True

        if can_move:
            new_state = (new_x, new_y, ghost_positions)
            children.append(Node(new_state))
    #print("Directions possibles :", [(child.value[0], child.value[1]) for child in children])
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


def evaluate(state, level, last_player_x, last_player_y, last_direction, powerup):
    player_x, player_y, ghost_positions = state
    score = 0

    num1 = (950 - 50) // 32
    num2 = 900 // 30

    # 1. Pénalité si le joueur ne bouge pas
    if abs(player_x - last_player_x) < 2 and abs(player_y - last_player_y) < 2:
        score -= 200
    
    if (last_player_x == player_x - 2 and player_x == last_player_x + 2) or (last_player_y == player_y - 2 and player_y == last_player_y + 2):
        score -= 300

    # 2. Bonus si le joueur continue dans la même direction
    if last_direction != -1:
        new_direction = get_direction(last_player_x, last_player_y, player_x, player_y)
        if new_direction == last_direction:
            score += 100
        last_direction = new_direction

    # 3. Analyse des fantômes
    in_danger = False
    if not powerup :
        for gx, gy in ghost_positions:
            dist = math.hypot(player_x - gx, player_y - gy)
            if dist < 150:
                in_danger = True
                score -= 20000 / (dist + 1)
                escape_vector_x = player_x - gx
                escape_vector_y = player_y - gy
                magnitude = max(1, math.hypot(escape_vector_x, escape_vector_y))
                escape_bonus = 2000 * (escape_vector_x**2 + escape_vector_y**2) / (magnitude**2)
                score += escape_bonus
            if dist < 80:
                in_danger = True
                score -= 1000

    # 4. Bonus immédiat pour avoir mangé une gomme
    case, scor, new_level = check_collision_state(state, level)
    #print("collision :",case, scor )
    if case == 2 :
        score += scor * 1000
        if in_danger :
            score += 1000000000000000000
    if case == 0 :
        score -= 10000000000
    else :
        score += scor * 1000



    # 6. Bonus pour la mobilité (éviter les pièges)
    possible_moves = generate_children(state, level)
    score += len(possible_moves) * 5

    return score, new_level


def min_max(node, depth, alpha, beta, maximizingPlayer, level, player_x, player_y, last_direction, powerup):
    if depth == 0 or is_terminal(node.value):
        score, _ = evaluate(node.value, level, player_x, player_y, last_direction, powerup)
        return score

    if maximizingPlayer:
        max_eval = -math.inf
        for child in generate_children(node.value, level):
            player_x_child, player_y_child, ghost_positions = child.value
            new_ghost_positions = move_ghosts(ghost_positions, player_x_child, player_y_child)
            updated_state = (player_x_child, player_y_child, new_ghost_positions)
            child.value = updated_state
            node.fils.append(child)
            _, new_level = evaluate(updated_state, level, player_x, player_y, last_direction, powerup)
            eval = min_max(child, depth - 1, alpha, beta, False, new_level, player_x, player_y, last_direction, powerup)
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval

    else:
        min_eval = math.inf
        for child in generate_children(node.value, level):
            player_x_child, player_y_child, ghost_positions = child.value
            new_ghost_positions = move_ghosts(ghost_positions, player_x_child, player_y_child)
            updated_state = (player_x_child, player_y_child, new_ghost_positions)
            child.value = updated_state
            node.fils.append(child)
            _, new_level = evaluate(updated_state, level, player_x, player_y, last_direction, powerup)
            eval = min_max(child, depth - 1, alpha, beta, True, new_level, player_x, player_y, last_direction, powerup)
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval


def is_terminal(state):
    # Pour le moment: jamais terminé sauf profondeur = 0
    return False

def get_direction(last_player_x, last_player_y, player_x, player_y):
    dx = player_x - last_player_x
    dy = player_y - last_player_y

    if abs(dx) > abs(dy):
        return 0 if dx > 0 else 1
    elif abs(dy) > 0:
        return 3 if dy > 0 else 2
    return -1


def find_best_move(state, depth, level, player_x, player_y, last_direction, powerup):
    root = Node(state)
    best_score = -math.inf
    best_move = None

    children = generate_children(state, level)
    if not children:
        return state

    for child in children:
        px, py, ghost_pos = child.value
        new_ghost_pos = move_ghosts(ghost_pos, px, py)
        child.value = (px, py, new_ghost_pos)
        _, new_level = evaluate(child.value, level, player_x, player_y, last_direction, powerup)
        score = min_max(child, depth - 1, -math.inf, math.inf, False, new_level, player_x, player_y, last_direction, powerup)
        print(score, best_score)
        if score > best_score or best_move is None:
            best_score = score
            best_move = child.value

    return best_move


