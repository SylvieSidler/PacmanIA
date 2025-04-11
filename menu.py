import pygame

class Menu:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font('freesansbold.ttf', 20)
        
        # Menu background dimensions
        self.menu_height = 40
        self.menu_rect = pygame.Rect(0, 0, 900, self.menu_height)
        
        # Define button dimensions
        button_width = 100
        button_height = 30  
        button_spacing = 20
        total_width = (button_width * 3) + (button_spacing * 2)
        start_x = (900 - total_width) // 2  # Center horizontally
        
        # Create button rectangles - centered vertically in thinner menu
        button_y = (self.menu_height - button_height) // 2
        self.buttons = {
            'Dijkstra': pygame.Rect(start_x, button_y, button_width, button_height),
            'A*': pygame.Rect(start_x + button_width + button_spacing, button_y, button_width, button_height),
            'MiniMax': pygame.Rect(start_x + (button_width + button_spacing) * 2, button_y, button_width, button_height)
        }
        
        self.colors = {
            'menu_bg': (30, 30, 30),    # Darker background
            'normal': (60, 60, 60),     # Button color
            'hover': (90, 90, 90),      # Hover color
            'active': (0, 120, 255),    # Active button color
            'text': (255, 255, 255),    # White text
            'message_bg': (60, 60, 60)  # Background for message
        }
        
        self.message = ""
        self.message_timer = 0
        self.active_button = None  # Track which button is active

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            for algorithm, button in self.buttons.items():
                if button.collidepoint(mouse_pos):
                    self.active_button = algorithm
                    if algorithm == 'A*':
                        self.message = "A* algorithm has been chosen for the ghosts"
                    else:
                        self.message = f"{algorithm} algorithm has been chosen"
                    self.message_timer = 60

    def draw(self):
        # Draw menu background
        pygame.draw.rect(self.screen, self.colors['menu_bg'], self.menu_rect)
        
        # Draw buttons
        mouse_pos = pygame.mouse.get_pos()
        for algorithm, button in self.buttons.items():
            color = self.colors['active'] if algorithm == self.active_button else \
                    self.colors['hover'] if button.collidepoint(mouse_pos) else \
                    self.colors['normal']
            pygame.draw.rect(self.screen, color, button, 0, 3)  # Smaller radius for rounded corners
            
            # Draw button text
            text = self.font.render(algorithm, True, self.colors['text'])
            text_rect = text.get_rect(center=button.center)
            self.screen.blit(text, text_rect)
        
        # Draw message with background if timer is active
        if self.message_timer > 0:
            message_text = self.font.render(self.message, True, self.colors['text'])
            message_rect = message_text.get_rect()
            message_bg_rect = message_rect.copy()
            message_bg_rect.inflate_ip(20, 10)
            message_bg_rect.center = (450, self.menu_height + 20)  # Show message just below menu
            message_rect.center = (450, self.menu_height + 20)
            
            pygame.draw.rect(self.screen, self.colors['message_bg'], message_bg_rect, 0, 3)
            self.screen.blit(message_text, message_rect)
            self.message_timer -= 1

    def get_height(self):
        return self.menu_height
    def get_height(self):
        return self.menu_height
