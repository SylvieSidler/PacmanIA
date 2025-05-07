WIDTH = 900
HEIGHT = 950
PACMAN_SPEED = 2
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
def heuristic(pos0, pos1):
    return abs(pos0[0] - pos1[0]) + abs(pos0[1] - pos1[1])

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
def astar_pathfinding(start, goal, level):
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
            neighbor_node.h = heuristic(neighbor_node.position, goal_node.position)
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
            return target
            
    # Look for power pellets first
    target = find_power_pellet(level, current_pos)
    if target:
        return target
        
    # Finally, look for regular pellets
    return find_closest_pellet(level, current_pos)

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
        # Get target based on current game state and ghost positions
        target = find_priority_target(level, (player_row, player_col), 
                                    ghosts, powerup)
        
        if not target:
            return player_x, player_y, autonomous_pacman_move.current_direction

        # If no nearby target but pellets exist, do a full board scan
        if not target:
            for row_idx, row in enumerate(level):
                for col_idx, cell in enumerate(row):
                    if cell in (1, 2):
                        tile_path = astar_pathfinding((player_row, player_col), 
                                                    (row_idx, col_idx), level)
                        if tile_path:
                            pacman_pixel_path = path_to_pixel_path(tile_path, HEIGHT, WIDTH)
                            break
                if pacman_pixel_path:
                    break
        else:
            # Get path to target
            tile_path = astar_pathfinding((player_row, player_col), target, level)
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