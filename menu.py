import pygame
import os

class Menu:
    def __init__(self, screen):
#-----------------Ajouter votre code ici-----------------#
        self.launch_astar = False
        self.launch_ucs = False
        self.launch_minmax = False
        self.launch_a_star_minmax = False
        # e.g. self.launch-djisktra = False (vous aurez a faire votre fonction pour le lancer)
#--------------------------------------------------------#
        self.screen = screen
        self.font = pygame.font.Font('freesansbold.ttf', 20)
        
        # Menu background dimensions
        self.menu_height = 40
        self.menu_rect = pygame.Rect(0, 0, 900, self.menu_height)
        
        # Define button dimensions
        button_width = 100
        button_height = 30  
        button_spacing = 15  # Reduced spacing to fit 4 buttons
        total_width = (button_width * 4) + (button_spacing * 3)
        start_x = (900 - total_width) // 2
        
        # Create button rectangles
        button_y = (self.menu_height - button_height) // 2
        self.buttons = {
            'Dijkstra UCS': pygame.Rect(start_x, button_y, button_width, button_height),
            'A*': pygame.Rect(start_x + button_width + button_spacing, button_y, button_width, button_height),
            'MiniMax': pygame.Rect(start_x + (button_width + button_spacing) * 2, button_y, button_width, button_height),
            'A* MinMax': pygame.Rect(start_x + (button_width + button_spacing) * 3, button_y, button_width, button_height)
        }
        
        self.colors = {
            'menu_bg': (30, 30, 30),
            'normal': (60, 60, 60),
            'hover': (90, 90, 90),
            'active': (0, 120, 255),
            'text': (255, 255, 255),
            'message_bg': (60, 60, 60)
        }
        self.active_algorithm = None
        self.message = ""
        self.message_timer = 0

    def set_active_algorithm(self, algorithm):
        self.active_algorithm = algorithm

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            for algorithm, button in self.buttons.items():
                if button.collidepoint(mouse_pos):
                    if algorithm == 'A*':
                        # Replace pygame.display.quit() with:
                        self.launch_astar = True
                    elif algorithm == 'Dijkstra UCS':
                        # Replace pygame.display.quit() with:
                        self.launch_ucs = True
                    elif algorithm == 'MiniMax':
                        # Replace pygame.display.quit() with:
                        self.launch_minmax = True                    
                    elif algorithm == 'A* MinMax':
                        # Replace pygame.display.quit() with:
                        self.launch_a_star_minmax = True
                    else:
                        self.message = f"{algorithm} algorithm has been chosen"
                        self.message_timer = 60

    # Add this method to check if A* should be launched
    def should_launch_astar(self):
        return self.launch_astar
    
    # Add this method to check if A* should be launched
    def should_launch_ucs(self):
        return self.launch_ucs
        
    def should_launch_minmax(self):
        return self.launch_minmax
    
    def should_launch_a_star_minmax(self):
        return self.launch_a_star_minmax

    def draw(self):
        # Draw menu background
        pygame.draw.rect(self.screen, self.colors['menu_bg'], self.menu_rect)
        
        # Draw buttons
        mouse_pos = pygame.mouse.get_pos()
        for algorithm, button in self.buttons.items():
            # Use active color if this is the active algorithm
            if algorithm == self.active_algorithm:
                color = self.colors['active']
            elif button.collidepoint(mouse_pos):
                color = self.colors['hover']
            else:
                color = self.colors['normal']
            pygame.draw.rect(self.screen, color, button, 0, 3)
            
            # Draw button text
            text = self.font.render(algorithm, True, self.colors['text'])
            text_rect = text.get_rect(center=button.center)
            self.screen.blit(text, text_rect)
        
        # Draw message if timer is active
        if self.message_timer > 0:
            message_text = self.font.render(self.message, True, self.colors['text'])
            message_rect = message_text.get_rect()
            message_bg_rect = message_rect.copy()
            message_bg_rect.inflate_ip(20, 10)
            message_bg_rect.center = (450, self.menu_height + 20)
            message_rect.center = (450, self.menu_height + 20)
            
            pygame.draw.rect(self.screen, self.colors['message_bg'], message_bg_rect, 0, 3)
            self.screen.blit(message_text, message_rect)
            self.message_timer -= 1

    def get_height(self):
        return self.menu_height
