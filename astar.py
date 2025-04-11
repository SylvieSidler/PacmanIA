def find_nearest_pellet(pacman_pos, level):
    """Find coordinates of nearest pellet or power pellet"""
    pacman_grid = pixel_to_grid(pacman_pos[0], pacman_pos[1])
    min_dist = float('inf')
    nearest = None
    
    for y in range(len(level)):
        for x in range(len(level[0])):
            # Check for pellet (1) or power pellet (2)
            if level[y][x] in [1, 2]:
                dist = manhattan_distance(pacman_grid, (x, y))
                if dist < min_dist:
                    min_dist = dist
                    nearest = (x, y)
    
    if nearest:
        # Convert back to pixel coordinates
        return grid_to_pixel(nearest[0], nearest[1])
    return None

def direction_to_move(current_pos, next_pos):
    """Convert position difference to direction (0: right, 1: left, 2: up, 3: down)"""
    dx = next_pos[0] - current_pos[0]
    dy = next_pos[1] - current_pos[1]
    
    # Account for screen wrap
    if abs(dx) > 450:  # Half the screen width
        dx = -dx  # Reverse direction for screen wrap
    
    if dx > 0:
        return 0  # Right
    elif dx < 0:
        return 1  # Left
    elif dy < 0:
        return 2  # Up
    elif dy > 0:
        return 3  # Down
    return None

def get_pacman_move(pacman_x, pacman_y, level):
    """Get next move direction for Pacman using A*"""
    # Find nearest pellet
    target = find_nearest_pellet((pacman_x, pacman_y), level)
    if not target:
        return None
        
    # Get path to pellet
    path = find_path(pacman_x, pacman_y, target[0], target[1], level)
    if path and len(path) > 1:
        # Get direction to next position
        return direction_to_move((pacman_x, pacman_y), path[1])
    return None

is_active = False

def print_selected():
    global is_active
    is_active = True
    print("A* algorithm has been selected!")

def deselect():
    global is_active
    is_active = False

def move_pacman_like_ghost(pacman_x, pacman_y, direction, turns_allowed, speed, target_x, target_y):
    """
    Moves Pacman using ghost movement logic - heading towards a target while respecting turns
    Returns: (new_x, new_y, new_direction)
    """
    new_x, new_y = pacman_x, pacman_y
    new_direction = direction
    
    # Try to move towards target using available turns
    if direction == 0:  # Moving right
        if target_x > pacman_x and turns_allowed[0]:
            new_x += speed
        elif not turns_allowed[0]:
            if target_y > pacman_y and turns_allowed[3]:
                new_direction = 3
                new_y += speed
            elif target_y < pacman_y and turns_allowed[2]:
                new_direction = 2
                new_y -= speed
            elif target_x < pacman_x and turns_allowed[1]:
                new_direction = 1
                new_x -= speed
    elif direction == 1:  # Moving left
        if target_x < pacman_x and turns_allowed[1]:
            new_x -= speed
        elif not turns_allowed[1]:
            if target_y > pacman_y and turns_allowed[3]:
                new_direction = 3
                new_y += speed
            elif target_y < pacman_y and turns_allowed[2]:
                new_direction = 2
                new_y -= speed
            elif target_x > pacman_x and turns_allowed[0]:
                new_direction = 0
                new_x += speed
    elif direction == 2:  # Moving up
        if target_y < pacman_y and turns_allowed[2]:
            new_y -= speed
        elif not turns_allowed[2]:
            if target_x > pacman_x and turns_allowed[0]:
                new_direction = 0
                new_x += speed
            elif target_x < pacman_x and turns_allowed[1]:
                new_direction = 1
                new_x -= speed
            elif target_y > pacman_y and turns_allowed[3]:
                new_direction = 3
                new_y += speed
    elif direction == 3:  # Moving down
        if target_y > pacman_y and turns_allowed[3]:
            new_y += speed
        elif not turns_allowed[3]:
            if target_x > pacman_x and turns_allowed[0]:
                new_direction = 0
                new_x += speed
            elif target_x < pacman_x and turns_allowed[1]:
                new_direction = 1
                new_x -= speed
            elif target_y < pacman_y and turns_allowed[2]:
                new_direction = 2
                new_y -= speed
            
    return new_x, new_y, new_direction

def pixel_to_grid(pixel_x, pixel_y, width=900, height=950):
    # Convert pixel coordinates to grid coordinates
    grid_x = pixel_x // (width // 30)
    grid_y = pixel_y // ((height - 50) // 32)
    return grid_x, grid_y

def grid_to_pixel(grid_x, grid_y, width=900, height=950):
    # Convert grid coordinates back to pixel coordinates
    pixel_x = grid_x * (width // 30) + (width // 60)  # Center of cell
    pixel_y = grid_y * ((height - 50) // 32) + ((height - 50) // 64)
    return pixel_x, pixel_y

def manhattan_distance(pos1, pos2):
    # Heuristic function
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

def get_valid_neighbors(current_pos, level):
    # Check all four directions (right, left, up, down)
    directions = [(1,0), (-1,0), (0,-1), (0,1)]
    neighbors = []
    
    for dx, dy in directions:
        new_x = current_pos[0] + dx
        new_y = current_pos[1] + dy
        
        # Check if position is within bounds and walkable (value < 3)
        if (0 <= new_x < len(level[0]) and 
            0 <= new_y < len(level) and 
            level[new_y][new_x] < 3):
            neighbors.append((new_x, new_y))
            
    return neighbors

def find_path(ghost_pixel_x, ghost_pixel_y, target_pixel_x, target_pixel_y, level):
    # Convert start and goal to grid coordinates
    start = pixel_to_grid(ghost_pixel_x, ghost_pixel_y)
    goal = pixel_to_grid(target_pixel_x, target_pixel_y)
    
    # A* implementation
    frontier = [(0, start)]  # Priority queue (f_score, position)
    came_from = {start: None}
    g_score = {start: 0}
    
    while frontier:
        current = frontier.pop(0)[1]
        
        if current == goal:
            # Reconstruct path
            path = []
            while current:
                path.append(grid_to_pixel(current[0], current[1]))
                current = came_from[current]
            return path[::-1]
            
        for next_pos in get_valid_neighbors(current, level):
            tentative_g = g_score[current] + 1
            
            if next_pos not in g_score or tentative_g < g_score[next_pos]:
                came_from[next_pos] = current
                g_score[next_pos] = tentative_g
                f_score = tentative_g + manhattan_distance(next_pos, goal)
                frontier.append((f_score, next_pos))
                frontier.sort()  # Keep frontier sorted by f_score
                
    return None  # No path found

def get_next_move(ghost_x, ghost_y, pacman_x, pacman_y, level):
    path = find_path(ghost_x, ghost_y, pacman_x, pacman_y, level)
    if path and len(path) > 1:
        return path[1]  # Return next position
    return ghost_x, ghost_y  # Stay in place if no path
