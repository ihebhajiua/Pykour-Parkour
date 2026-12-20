import pygame

# Define custom Pygame event types
START_LEVEL = pygame.event.custom_type()
PAUSE_GAME = pygame.event.custom_type()
RESUME_GAME = pygame.event.custom_type()
OPEN_SETTINGS = pygame.event.custom_type()
CLOSE_SETTINGS = pygame.event.custom_type()
RETURN_MENU = pygame.event.custom_type()
PLAYER_DIED = pygame.event.custom_type()
PLAYER_FINISHED = pygame.event.custom_type()
LEVEL_ENDED = pygame.event.custom_type()

def post_event(event_type, **data):
    """Helper to post a custom event with optional payload data."""
    pygame.event.post(pygame.event.Event(event_type, data))
