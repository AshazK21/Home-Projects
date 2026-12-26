#level.py
import pygame



class Camera: 
    def __init__(self, width, height, zoom = 2): #Sets the zoom to 2x so the player can only see the room that they are in.
        self.offset = pygame.math.Vector2(0, 0) #The offset is set to the position of the camera in the game world
        self.width = width
        self.height = height
        self.zoom = zoom
        
    def follow (self, target):
        # Center the camera towards the player
        self.offset.x = target.rect.centerx - self.width // 2
        self.offset.y = target.rect.centery - self.height // 2
    
    def apply(self, rect):
        # move the object in parellel to the draw position
        return rect.move(-self.offset.x, -self.offset.y) # As the player movse forward right, the camera moves backeard left and vice versa

