from board import boards

# directions : 0-RIGHT, 1-LEFT, 2-UP, 3-DOWN

# opti possible : utiliser heapq pour la priority queue
def ucs(start:tuple[int,int], board:list[list[int]]) -> list[tuple[int,int]]:
    """start : position (x,y) de départ \n
    board : tableau du jeu de taille [33][30]\n
    return : liste de positions (x,y) du chemin trouvé \n
    """
    pq = [] # (total_cost:int, position:tuple[int,int], path:list)
    pq.append((0, start, [])) 
    visited = [] # liste des positions déjà visitées
    first_iteration = True
    first_gum_path = None
    
    print("\n---- Début de l'algorithme UCS ----\n")
    print("start :", start, "-> ", board[start[0]][start[1]])

    while len(pq) > 0:
        # current_pos : position avec le plus petit coût
        pq.sort(key=lambda x: x[0]) # pq triée dans l'ordre de coût croissant
        current_cost, current_pos, current_path = pq.pop(0)

        # print("\ncurrent_cost : ", current_cost, " for current_pos : ", current_pos, " -> ", board[current_pos[1]][current_pos[0]])

        if not first_iteration: # on s'en fiche si on est sur une gomme à la première itération 
            tile = board[current_pos[1]][current_pos[0]]

            if tile == 2:  
                print("Super-gomme trouvée")
                return current_path + [current_pos]
            if tile == 1:
                first_gum_path = current_path + [current_pos]  # Stocker la première gomme simple trouvée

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
                    new_cost += 1 - 50/100
                case _: # le reste : mur 
                    continue
            
            pq.append((new_cost, neighbor, current_path + [current_pos]))

    # Si on sort de la boucle sans trouver de super-gomme, retourner le chemin vers la première gomme
    if first_gum_path is not None :
        return first_gum_path
    else : 
        return []


if __name__ == "__main__":
    start = (15, 24) # position de départ en (x,y)
    res = ucs(start, boards)
    print("\n---- Fin de l'algorithme UCS ----\n")
    print("Chemin trouvé : ")
    print(res)
