import pygame
from collisions import check_solid_tiles

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, tmx_data, image, health = 1, speed = 0.5, room = None):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y)) #Sets the position of the enemy as (x, y)
        self.health = health
        self.speed = speed
        self.direction = -1 #Starts moving left in the negative direction
        self.room = room
        self.tmx_data = tmx_data

    def taking_damage (self, amount): 
        self.health -= amount
        if self.health <= 0:
            self.kill()

    def update (self, player):
        if self.room != None and player.room != self.room :
            return 
        
        if self.direction == 1: #Checks the horizontal position of the tile in front of the enemy, +1 to be just in front of the enemy
            check_front_x = self.rect.right +1
        else: 
            check_front_x =  self.rect.left -1
        check_front_y = self.rect.bottom +1 #Checks the vertical position at the enemy's feet, -1 to be just at the bottom of the enemy
        tx_front = check_front_x // self.tmx_data.tilewidth #Gets the tile coordinates of the tile in front of the enemy
        ty_front = self.rect.centery // self.tmx_data.tileheight 
        tx_below = check_front_x // self.tmx_data.tilewidth #Gets the tile coordinates of the tile below the enemy
        ty_below = (self.rect.bottom + 3) // self.tmx_data.tileheight #Set to +1 to be just below the enemy's feet

        obstacle_ahead = check_solid_tiles(self.tmx_data, tx_front, ty_front) #Checks if there is a solid tile in front of the enemy
        no_ground_ahead = not check_solid_tiles(self.tmx_data, tx_below, ty_below) #Checks if there is no solid tile below the enemy

        next_rect = self.rect.move(self.direction * self.speed, 0) #Predicts the next position of the enemy based on its current direction and speed

        #Atopping the eneemy goiing through doors
        for obj in self.tmx_data.objects:
            if obj.properties.get("Type") == "Door": # IF the object has the custom property "Type" = "Door"
                door_rect = pygame.Rect(obj.x, obj.y, obj.width, obj.height) #Creates the object in the game based on it's width and height in the tilemap.
                if next_rect.colliderect(door_rect): #If the next tile is a door
                    obstacle_ahead = True #Treats it as an obsacle ahead that the enemy can't go through.
                    break #Stops the enemy from moving in that direction.

        if obstacle_ahead or no_ground_ahead: #If there is an obstacle  or no ground ahead, turn around
            self.direction *= -1
            self.image = pygame.transform.flip(self.image, True, False) #Flips the enemy image when changing direction, so they are facing the direction they are moving.
        else:
            self.rect.x += self.direction * self.speed
            

#Shooter enemy that can shoot bullets at the player
class Shooter(Enemy):
    def __init__ (self, x, y, tmx_data, bullet_group, health = 1, speed = 0.5, shoot_cooldown = 0.5, room = None, image = None):
        super().__init__(x, y, tmx_data, image, health, speed, room = room)
        self.image = pygame.image.load(("Shooter_image.png")).convert_alpha() #Loads the shooter's image and into a format that Pygame can use efficiently
        self.image = pygame.transform.scale(self.image, (34, 34))
        self.direction = 1 #1 is right, -1 is left
        self.speed = 1
        self.bullet_group = bullet_group
        self.shoot_cooldown = shoot_cooldown * 60 #Converts seconds to frames as the game runs at 60FPS
        self.shoot_timer = 0
        self.tmx_data = tmx_data 
        
        
    def update (self, player):
        super().update(player) #Calls the update from the Enemy class to handle enemy movement and collisions
        if self.room != player.room:
            return
        
        #Shooting mechanics
        self.shoot_timer += 1
        if self.shoot_timer >= self.shoot_cooldown:
            if self.direction == 1:
                bullet_spawn_x = self.rect.right - 4
                bullet_spawn_y = self.rect.y + 18
            else:
                bullet_spawn_x = self.rect.left + 4
                bullet_spawn_y = self.rect.y + 18
               
                

            bullet = EnemyBullet(bullet_spawn_x, bullet_spawn_y, self.direction, self.room)
            self.bullet_group.add(bullet)#Adds the bullet to the bullet group
            self.shoot_timer = 0
        
       
    def is_solid(self, tx, ty): #Repeated code from collisions.py and main.py to check if the tile is solid
            if tx < 0 or ty < 0 or tx >= self.tmx_data.width or ty >= self.tmx_data.height: 
                return False #Skips looking for tiles if the tile is out of bounds

            for layer in self.tmx_data.visible_layers:
                if hasattr(layer, "data"): #This means taht it is a tile layer
                    gid = layer.data[ty][tx]  # Get the tile ID at the current position
                    props = self.tmx_data.get_tile_properties_by_gid(gid)  # Get the properties of the tile
                    if props and props.get("solid"):
                        return True #Every other tile is solid
            return False  #If no solid tile is found, return


#Heavy enemy shoots larger bullets but slower rate of fire and moves slower but has omre health. 
class Heavy(Shooter):
    def __init__ (self, x, y, tmx_data, bullet_group, room = None, image = None):
        if image == None:
            image = pygame.Surface ((42,40))
            image.fill (0,0,200) 
        super().__init__(x, y, tmx_data, bullet_group, health=3, speed=1, shoot_cooldown=2, room = room, image = image)
        self.image = image
        self.health = 3
        self.speed = 1
        self.shoot_cooldown = 2 * 60 #Shoots every 2 seconds
        
        
        
class Flyer(Enemy):
    def __init__ (self, x, y, tmx_data, bullet_group = None, health = 1, speed = 2, room = None, image = None):
        if image == None:
            image = pygame.Surface ((25,30))
            image.fill ((0,200,0))
        super().__init__(x, y, tmx_data, image, health, speed, room = room)
        self.speed = 2
        


    def update(self, player ):
        if self.room != player.room: #Enemy only chases player if they are in the same room
           return #Returns nothing untill the player is in the same room as the enemy.
        if player.rect.centerx > self.rect.centerx: 
            self.rect.x += self.speed
        elif player.rect.centerx < self.rect.centerx:
            self.rect.x -= self.speed

        if player.rect.centery > self.rect.centery: 
            self.rect.y += self.speed
        elif player.rect.centery < self.rect.centery:
            self.rect.y -= self.speed
           

class EnemyBullet (pygame.sprite.Sprite):
    def __init__ (self, x,y, direction, room):
        super().__init__()
        self.image = pygame.Surface((6,3))
        self.image.fill ((255,0,0))
        self.rect = self.image.get_rect(center= (x,y))
        self.speed = 5 * direction
        self.room = room

    def update(self, player) :
        if self.room != player.room : #Removes the bullet if the player is not in the same room as the enemy so bullets don't go through walls.
            self.kill()
            return
        
        self.rect.x += self.speed #Moves the bullet in the direction it was shot
        
        #Checking for bullet collisions with solid tiles
        tx = self.rect.centerx // player.tmx_data.tilewidth
        ty = self.rect.centery // player.tmx_data.tileheight
        if check_solid_tiles(player.tmx_data, tx, ty):
            self.kill()

        #Stopping bullets going through doors
        for obj in player.tmx_data.objects:
            if obj.properties.get("Type") == "Door":
                door_rect = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
                if self.rect.colliderect(door_rect):
                    self.kill()
                    return
        
        #If bullet hits player then it disappears and the player takes damage and gets knocked back
        if self.rect.colliderect(player.rect):
            knockback = 8
            if self.speed > 0: #Bullet is moving right
                player.rect.x += knockback
            else: #Bullet is moving left
                player.rect.x -= knockback
            player.rect.y -= knockback * 0.75 #Knock the player up slightly
            self.kill()


           
