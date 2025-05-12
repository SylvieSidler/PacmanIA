from board import boards

WIDTH = 900
HEIGHT = 950
TILE_HEIGHT = 28
TILE_WIDTH = 30
RIGHT = 0
LEFT = 1
UP = 2
DOWN = 3

# opti possible : utiliser heapq pour la priority queue
def ucs(start:tuple[int,int], board:list[list[int]], powerup=False, vulnerable_ghosts=None, dangerous_ghosts=None) -> list[tuple[int,int]]:
    """start : position (x,y) de départ \n
    board : tableau du jeu de taille [33][30]\n
    powerup : si True, priorise les fantômes\n
    ghost_positions : liste de tuples (x,y) des positions des fantômes non mangés\n
    -> return : liste de positions (x,y) du chemin trouvé \n
    """
    pq = [] # (total_cost:int, position:tuple[int,int], path:list)
    pq.append((0, start, [])) 
    visited = [] # liste des positions déjà visitées
    first_iteration = True
    first_gum_path = None
    first_ghost_path = None
    
    while len(pq) > 0:
        # current_pos : position avec le plus petit coût
        pq.sort(key=lambda x: x[0]) # pq triée dans l'ordre de coût croissant
        current_cost, current_pos, current_path = pq.pop(0)

        # Si powerup actif et position = fantôme non mangé
        if powerup and vulnerable_ghosts and current_pos in vulnerable_ghosts:
            return current_path + [current_pos]  # Chemin direct vers le fantôme

        tile = board[current_pos[1]][current_pos[0]]
        
        if first_iteration: # on s'en fiche si on est sur une gomme à la première itération 
            if tile >= 3 :
                print("Mur trouvé")
                continue
        else :
            if tile == 2:  # Super-gomme
                if not powerup:  # Si pas de powerup, prioriser super-gomme
                    return current_path + [current_pos]
                elif not first_ghost_path:  # Si powerup mais pas de fantôme trouvé
                    first_gum_path = current_path + [current_pos]
            elif tile == 1:  # Gomme simple 
                if not first_gum_path and not first_ghost_path:
                    first_gum_path = current_path + [current_pos]

        first_iteration = False

        if current_pos in visited:
            continue # passer à la prochaine itération

        visited.append(current_pos)

        # Pour chaque voisin accessible de la position actuelle on note ses voisins
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            new_cost = current_cost 
            neighbor = (current_pos[0] + dx, current_pos[1] + dy)

            if neighbor[0] < 0 or neighbor[0] >= len(board[0]) or neighbor[1] < 0 or neighbor[1] >= len(board):
                continue

            match board[neighbor[1]][neighbor[0]]:
                case 0 : # case vide
                    new_cost += 1 
                case 1: # case gomme
                    new_cost += 1 - 25/100
                case 2: # case super-gomme
                    new_cost += 1 - 50/100 if not powerup else 1  # Moins attractif si powerup
                case _: # le reste : mur 
                    continue

            # Ajuster le coût en fonction des fantômes dangereux (toujours à éviter)
            if dangerous_ghosts:
                for ghost_pos in dangerous_ghosts:
                    dist_to_ghost = abs(neighbor[0] - ghost_pos[0]) + abs(neighbor[1] - ghost_pos[1])
                    if dist_to_ghost < 4:  # Distance de sécurité
                        new_cost += (4 - dist_to_ghost) * 2

            # Ajuster le coût en fonction des fantômes chassables
            if vulnerable_ghosts:
                for ghost_pos in vulnerable_ghosts:
                    dist_to_ghost = abs(neighbor[0] - ghost_pos[0]) + abs(neighbor[1] - ghost_pos[1])
                    if powerup:
                        # Réduire le coût pour attraper les fantômes
                        new_cost -= max(0, (5 - dist_to_ghost)) * 0.5
                    else:
                        # Augmenter le coût pour éviter les fantômes
                        new_cost += max(0, (5 - dist_to_ghost) * 2)


            pq.append((new_cost, neighbor, current_path + [current_pos]))

    # Retourner le meilleur chemin trouvé
    if powerup and first_ghost_path:
        return first_ghost_path
    elif first_gum_path:
        return first_gum_path
    else:
        return []

def transfToBoardDirection(tile_path):
    directions = []
    for i in range(1, len(tile_path)):
        x1, y1 = tile_path[i - 1]
        x2, y2 = tile_path[i]

        if x2 == x1 and y2 == y1 + 1:
            directions.append(3)  # bas
        elif x2 == x1 and y2 == y1 - 1:
            directions.append(2)  # haut
        elif x2 == x1 - 1 and y2 == y1:
            directions.append(1)  # gauche
        elif x2 == x1 + 1 and y2 == y1:
            directions.append(0)  # droite
        else:
            raise ValueError(f"Invalid move from {(x1, y1)} to {(x2, y2)}")

    return directions

# Convert tile path to pixel path
def transfPathToPixel(tile_path):
    pixel_path = []
    for row, col in tile_path:
        pixel_x = col * TILE_HEIGHT 
        pixel_y = row * TILE_WIDTH 
        pixel_path.append((pixel_y, pixel_x))
    return pixel_path


if __name__ == "__main__":
    # Calculate current tile position
    player_x = 450
    player_y = 750
    center_x = player_x + 23
    center_y = player_y + 24
    player_col = center_x // TILE_WIDTH
    player_row = center_y // TILE_HEIGHT
    start = (15, 24)
    start = (player_col, player_row)

    res = ucs(start, boards)
    print(f"Chemin trouvé à partir de {start} -> {boards[start[1]][start[0]]} ")
    print("\nPath :", res)
    if res : print("\nDirections :", transfToBoardDirection(res), "\nPixels :", transfPathToPixel(res))
