#player.py
import pygame
from collisions import check_solid_tiles


class Player(pygame.sprite.Sprite): 
    def __init__(self, x, y, screen_w, screen_h, room = None):
        self.room = None 
        super().__init__()
        self.image = pygame.image.load(("Player_image.png")).convert_alpha() #Loads the player image and into a format that Pygame can use efficiently
        self.image = pygame.transform.scale(self.image, (16, 32))
        self.rect = self.image.get_rect(topleft=(x, y)) #Gets the x and y position of the player.
        self.vel = pygame.Vector2(0, 0) #Starting velocity of the player
        self.jump_pressed = False
        self.jump_cut = -4 #Limits the jump height for shorter jumps.
        self.score = 0 #Initial score of the player is 0
        self.room = room
        self.direction = 1 #1 is right, -1 is left
        self.aiming_direction = 1 #1 is right, -1 is left

        #Movement Physics for player
        self.speed = 4
        self.gravity = 1.2 #Gravity applied to the player, determines how fast the player is pulled down
        self.jump_power = -10 #negative for upward movement against gravity
        self.vel_y = 0
        self.on_ground = False 

        self.screen_w = screen_w 
        self.screen_h = screen_h 
        
        #Shooting mechanics
        self.shoot_timer = 0
        self.bullets = pygame.sprite.Group() #Group to hold all player bullets
        self.shoot_pressed = False
        self.mouse_pressed = False


    def keys_input(self):
        #Movement
        keys = pygame.key.get_pressed() # Gets all key presses
        mouse = pygame.mouse.get_pressed() # Gets all mouse button presses
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.move_horizontally(-self.speed, self.tmx_data) #Moving left means moving in a horizontal x direction which is treated as negative
            self.direction = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.move_horizontally(self.speed, self.tmx_data) #Moving right  means moving in a horizontal x direction which is treated as positive
            self.direction = 1
        if keys[pygame.K_SPACE] and self.on_ground:
            if self.on_ground and not self.jump_pressed:
                self.vel_y = self.jump_power
                self.on_ground = False
            self.jump_pressed = True
        else: 
            self.jump_pressed = False
        self.aiming = mouse[2] or keys[pygame.K_LSHIFT] #Right mouse button or left shift key for aiming


        #Aiming for Keyboard and mouse input
        
        #Shooting for keyboard input
        shoot_key = keys[pygame.K_e]
        if shoot_key and not self.shoot_pressed: #Only shoots when the mouse button is pressed.
            self.shoot()
        self.shoot_pressed = shoot_key #Updates the shoot pressed state

        #Shooting for mouse  input
        shoot_mouse = mouse[0] #Left mouse button for shooting
        if shoot_mouse and not self.mouse_pressed: #Only shoots when the mouse button is pressed.
            self.shoot()
        self.mouse_pressed = shoot_mouse #Updates the mouse pressed state

    def move_horizontally(self,dx, tmx_data): #Checks for horizontal movement and collisions
        self.rect.x += dx # Player moves with the distance it is from the x coordinates
        tile_top = self.rect.top // tmx_data.tileheight 
        tile_bottom = (self.rect.bottom - 1) // tmx_data.tileheight
        
        #If player is moving right
        if dx > 0:
            tile_right = (self.rect.right - 1) // tmx_data.tilewidth
            for ty in range (tile_top, tile_bottom + 1):
                if check_solid_tiles(tmx_data, tile_right, ty):
                    self.rect.right = tile_right * tmx_data.tilewidth #aif player moves right towards a solid tile and hit the tile, their movment right completely stops. 
                    break

        elif dx < 0: # Player is moving left
            tile_left = self.rect.left // tmx_data.tilewidth
            for ty in range(tile_top, tile_bottom + 1):
                if check_solid_tiles(tmx_data, tile_left, ty):
                    self.rect.left = (tile_left + 1) * tmx_data.tilewidth
                    break

        
    def apply_gravity(self, tmx_data): #Checks for gravity and vertical movement and collisions
        self.vel_y += self.gravity
        if self.vel_y > 10:
            self.vel_y = 10
        
        #Shorten jump if jump key is released earlier
        keys = pygame.key.get_pressed()
        if not keys[pygame.K_SPACE] and self.vel_y < self.jump_cut:
            self.vel_y = self.jump_cut

        self.vel_y = min(self.vel_y, 10)  # Limit fall speed depending on the jump power
        self.rect.y += self.vel_y
        self.on_ground = False

        #check vertical collisions with "solid" property tiles
        tile_left = self.rect.left// tmx_data.tilewidth
        tile_right = (self.rect.right - 1) // tmx_data.tilewidth

        if self.vel_y > 0:  #Falling down
            tile_bottom = (self.rect.bottom -1) // tmx_data.tileheight
            for tx in range(tile_left, tile_right + 1):
                if check_solid_tiles(tmx_data, tx, tile_bottom):
                    self.rect.bottom = tile_bottom * tmx_data.tileheight #If the player hits the ground, they will stick to it and can run and jump up along it without falling through.
                    self.vel_y = 0
                    self.on_ground = True
                    break
        
        elif self.vel_y < 0:  #Jumping up
            tile_top = self.rect.top // tmx_data.tileheight
            for tx in range(tile_left, tile_right + 1):
                if check_solid_tiles(tmx_data, tx, tile_top):
                    self.rect.top = (tile_top + 1) * tmx_data.tileheight #If the player hits the top of a tile, they instanly stop going up.
                    self.vel_y = 0 
                    break            

    def stay_on_screen(self): #Makes sure the player cannot croos any boundaries of the tilemap.
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > self.screen_w:
            self.rect.right = self.screen_w
        if self.rect.bottom > self.screen_h:
            self.rect.bottom = self.screen_h
            self.vel_y = 0
            self.on_ground = True

    #Shooting mechanics
    def shoot(self):
        dx, dy = self.get_aim_direction()
         

        bullet_spawn_x = self.rect.centerx + dx * 10 #Spawns the bullet slightly in front of the player
        bullet_spawn_y = self.rect.centery + dy * 10 #Spawns the bullet slightly above the player

        bullet = PlayerBullet(bullet_spawn_x, bullet_spawn_y, dx, dy, self.room)
        self.bullets.add(bullet) #Adds the bullet to the bullet group
        self.shoot_timer = 0 #Resets the shoot timer after shooting


    def get_aim_direction(self):
        if self.aiming:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            screen_center_x = self.screen_w // 2
            screen_center_y = self.screen_h // 2
            dx = mouse_x - screen_center_x
            dy = mouse_y - screen_center_y
            length = (dx ** 2 + dy ** 2) ** 0.5
            if length == 0:
                return self.direction, 0
            return dx / length, dy / length
        else:
            return self.direction, 0
        

    def update(self, tmx_data): #Updates the player position, movement and collisions
        self.tmx_data = tmx_data
        self.keys_input()
        self.apply_gravity(tmx_data)
        self.stay_on_screen()
        self.shoot_timer += 1
        self.bullets.update(tmx_data, self.enemies) #Updates all bullets in the bullet group
        if self.direction == -1:
            self.image = pygame.transform.flip(self.image, True, False) #Flips the player image when changing direction, so they are facing the direction they are moving. True is horizontal flip, False is vertical flip, 
        else:
            self.image = pygame.transform.flip(self.image, False, False) #Flips the player image when changing direction, so they are facing the direction they are moving. False is horizontal flip, False is vertical flip,

        self.bullets.update(tmx_data, self.enemies) #Updates all bullets in the bullet group, passing in the tilemap data and enemies for collision detection

class PlayerBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy, room):
        super().__init__()
        self.image = pygame.Surface((6, 3))
        self.image.fill((0, 255, 0)) #Green bullet for now
        self.rect = self.image.get_rect(center=(x, y))
        self.room = room
        self.dx = dx * 7 #Bullet speed
        self.dy = dy * 7

    def update(self, tmx_data, enemies):
        self.rect.x += self.dx
        self.rect.y += self.dy

        #Bullet hitting solid tiles
        tx = self.rect.centerx // tmx_data.tilewidth
        ty = self.rect.centery // tmx_data.tileheight
        if check_solid_tiles(tmx_data, tx, ty):
            self.kill()
            return #bullet dissappers after hitting a solid tile
        
        #Bullet hitting enemies
        for enemy in enemies:
            if self.rect.colliderect(enemy.rect) and self.room == enemy.room:
                enemy.health -= 1
                self.kill()
                if enemy.health <= 0:
                    enemy.kill()
                return
                
         