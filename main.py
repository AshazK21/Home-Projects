# main.py
import pygame
import sys
import pytmx
from pytmx.util_pygame import load_pygame #Optimises the tmx file to run on the pygame window
from settings import * #Imports everything from settings.py
from player import Player #Imports the Player class from player.py
from level import  Camera #Imports the create_level function and Camera class from level.py
from collisions import check_solid_tiles #Imports the check_solid_tiles function from collisions.py
from coins import Coin #Imports the Coin class from collisions.py
from enemy import Shooter, Heavy, Flyer #Imports the enemy classes from enemy.py

pygame.init()
pygame.display.set_caption("Pygame Platformer") 
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT)) #Sets the screen size to 2x the width and height of the screen
clock = pygame.time.Clock() #Ensures that the game runs at constant frame rate

#Background
background = pygame.image.load("Background.png").convert() #loads the background image file


#Loading tilemap
tmx_data = load_pygame("LEVEL 1 TILEMAP.tmx")
def draw_tilemap (surface, tmx_data, camera): #Draws the tilemap on the screen
    for layer in tmx_data.visible_layers: #Checks the visible layers in the tilemap
        if hasattr(layer, "tiles") and layer.name != "Coins": #Draws the tiles if the layer has tiles, doesn't draw the coin layer for now as it only treats the tiles as solid, not the coins.
            for x, y, image in layer.tiles(): #Does this for every tile in the layer
                pos = pygame.Rect(x * tmx_data.tilewidth, y * tmx_data.tileheight, tmx_data.tilewidth, tmx_data.tileheight) #Optimises the pygame window for the tile sizes
                surface.blit(image, camera.apply(pos)) #Displays the tile based on the camera position
 
def check_collisions (player_rect, tmx_data):
    collisions = {"solid": False, "hazard": False, "coins": False} #Checks for collisions with solid tiles, hazards and coins
    check_corners = [(player_rect.left, player_rect.top), (player_rect.right-1, player_rect.top), (player_rect.left, player_rect.bottom-1), (player_rect.right-1, player_rect.bottom-1)] #Checks the corners of the player (treated as a rectangle) 
    max_tx = tmx_data.width -1 #-1 to make sure that tiles do not overlap with the edges of the tilemap and other tiles
    max_ty = tmx_data.height -1

    #Optimissing tile psotions from the tilemap (tx,ty) to the centre of the tilemap (cx,cy).
    for cx, cy in check_corners:  #Checks each corner of the player rectangle
        tx = cx // tmx_data.tilewidth #Converts the corner x position to tile x position
        ty = cy // tmx_data.tileheight #Converts the corner y position to tile y position
        if tx < 0 or tx > max_tx or ty < 0 or ty > max_ty: #Checks if the tile is within the bounds of the tilemap
            continue  # If not, skip to the next corner

        if check_solid_tiles(tmx_data, tx, ty): #Checks if the tile is solid
            collisions["solid"] = True #If it is solid, set the solid collision to true     
    return collisions 

# Setup
all_sprites = pygame.sprite.Group() #Creates a single group to hold all sprites in the game
coins = pygame.sprite.Group() #Creates a group to hold all coins in the game
enemy_group = pygame.sprite.Group() #Creates a group for all enemies
enemy_bullets = pygame.sprite.Group() #Creates a group for all enemy projectiles
player_width, player_height = 16, 32 #Width and height of the player
spawn_x, spawn_y = 0, 0  #Default spawn position

#Finding the spawn position of the player from the object in the tmx file
for obj in tmx_data.objects: #Checks the objects in the tmx file
    if obj.name == "Spawn": #Coresponds to the spawn object layer
        spawn_x = int(obj.x)  # Centers the spawn position based on the width of the spawn point object
        spawn_y = int(obj.y - player_height ) #Adjusts the y position to the bottom of the spawn point object
        break

#Loading coins from the tilemap
for layer in tmx_data.layers: #Checks the visible layers in the tilemap
    if hasattr(layer, "tiles") and layer.name == "Coins":  #Checks if the layer has data and is part of the coins tile layer
        for x, y, image in layer.tiles(): #Checks every tile in the layer
            coin = Coin(x * tmx_data.tilewidth, y * tmx_data.tileheight, image) #Creates a coin at the position of the tile
            coins.add(coin) #Adds the coin to the coins group
            all_sprites.add(coin) #Adds the coin to the all_sprites group

#Loading enemies from the tilemap
for obj in tmx_data.objects: #Checks the object layers in the tmx file.
    if obj.properties.get("Type") == "Enemy": #Checks the custom properties to get the property Type which is set to Enemy
        enemy_type = obj.properties.get ("EnemyType", "Shooter") #Checks the custom properties to see the property EnemyType is set to Shooter
        room = obj.properties.get("room", None) #Checks the room that the enemy is in.
        if room != None: #Enemy must always be in a room.
            room = int(room)
        #Matching the enemy tile image with the object in the tilemap
        tile_x = int(obj.x) // tmx_data.tilewidth
        tile_y = int(obj.y) // tmx_data.tileheight 
        enemy_image = None 

        for layer in tmx_data.visible_layers:
            if hasattr(layer, "data") and layer.name == "EnemyTiles": #This means that it is a tile layer
                gid = layer.data[tile_y][tile_x] #Gets the tile ID at the current position
                if gid != 0: #Gid means "Group ID" and is used to identify each tile from the tilemap, this line is checking whether a tile exists at the current position.
                    enemy_image = tmx_data.get_tile_image_by_gid(gid) #Gets the image of the tile based on its GID
        if enemy_image == None:
            enemy_image = pygame.Surface((32,32))
            enemy_image.fill((200,0,0))

        health = int(obj.properties.get ("Health")) #Resorts to the default health every time the game runs.
        ememy_y = obj.y - enemy_image.get_height() #Adjusts the y position to the bottom of the enemy tile object
        if enemy_type == "Shooter":
            enemy = Shooter(obj.x, ememy_y+30, tmx_data, enemy_bullets, room = room, image = enemy_image)
            enemy.health = health
            pygame.draw.rect(screen, (255, 0, 0), enemy.rect, 1)
        elif enemy_type == "Heavy":
            enemy = Heavy(obj.x, ememy_y, tmx_data, enemy_bullets, room = room, image = enemy_image)
            enemy.health = health
        elif enemy_type == "Flyer":
            enemy = Flyer(obj.x, ememy_y, tmx_data, enemy_bullets, room = room, image = enemy_image)
            enemy.health = health
        else:
            continue

        enemy.health = health
        enemy_group.add(enemy)
        all_sprites.add(enemy)


#Checking the room that the player is in
def check_player_room (player, tmx_data):
    for obj in tmx_data.objects:
        if "room" in obj.properties :
            room_id = int(obj.properties["room"])
            rect = pygame.Rect(obj.x, obj.y, obj.width, obj.height)
            if rect.collidepoint(player.rect.center):
                player.room = room_id
                return

#Player spawning and camera zooming
player = Player(spawn_x, spawn_y, SCREEN_WIDTH, SCREEN_HEIGHT) #The player is created at the spawn position
all_sprites.add(player) 
player.enemies = enemy_group #Assigns the enemy group to the player so that the player can interact with the enemies such as shooting them.

camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)) #Creates a surface to draw the game on so it can be scaled with the camera
zoom = 4 #Sets the zoom level to 2x, so the player can only see the room that they are in.

#Runnkng the game loop
running = True
while running:
    for event in pygame.event.get(): #Checks for any events in the game
        if event.type == pygame.QUIT:
            running = False 

    game_surface.fill((94, 94, 94)) #Fills the game surface with a grey colour

    player.update(tmx_data) #Updates the player position based on the tilemap data
    check_player_room(player, tmx_data)
    enemy_group.update(player) #Updates the enemy group based on the player's position
    enemy_bullets.update(player) #Updates the enemy projectiles based on the player's position
    player.bullets.update(tmx_data, enemy_group) #Updates the player's bullets based on the tilemap data and enemy group

    collisions = check_collisions(player.rect, tmx_data)  #Checks for collisions with the tilemap
    camera.follow(player)  #update camera position based on player position

    # Drawing the tilemap and sprites
    draw_tilemap(game_surface, tmx_data, camera) # Draws the tilemap on the screen based on the tmx file and camera position
    for sprite in all_sprites:
        game_surface.blit(sprite.image, camera.apply(sprite.rect)) #Draws the image of the camera at the player's position
    for bullet in enemy_bullets:
        game_surface.blit(bullet.image, camera.apply (bullet.rect)) #Draws the image of the bullets coming in and out of the camera depending on the player's position 
    for bullet in player.bullets:
        game_surface.blit(bullet.image, camera.apply(bullet.rect)) #Draws the image of the bullets coming in and out of the camera depending on the player's position–=

    #Zooming and centering the player on the screen
    scaled_surface = pygame.transform.scale(game_surface, (SCREEN_WIDTH * zoom, SCREEN_HEIGHT * zoom))  #Scales the game surface to fit the screen
    player_screen_x = (player.rect.centerx - camera.offset.x) * zoom #Gets the x position of the player on the screen so the player is in the centre
    player_screen_y = (player.rect.centery - camera.offset.y) * zoom
    target_x = SCREEN_WIDTH // 2 # Divides by 2 to get the centre of the screen
    target_y = SCREEN_HEIGHT // 2
    offset_x = target_x - player_screen_x  #Gets the offset to centre the player on the screen
    offset_y = target_y - player_screen_y  #Gets the offset to centre the player on the screen
    screen.blit(scaled_surface, (offset_x, offset_y))  #Draws the scaled surface on the screen
    
    #Collisions with coins
    coin_collect = pygame.sprite.spritecollide(player, coins, True)  #Checks for collisions with the player and coins
    if coin_collect:
        player.score += len(coin_collect)
    # Drawing coin score
    font = pygame.font.SysFont ("Arial", 24) #Loads the Arial font with a size of 24
    score_text = font.render(f"Score: {player.score}", True, (255, 255, 255))  #Renders the score text as the player collects coins
    screen.blit(score_text, (10, 10))  #Draws the score text on the screen at the top left corner
    
    #Collisions with enemies
    for enemy in enemy_group:
        if pygame.sprite.collide_rect(player, enemy):
            if player.rect.centerx < enemy.rect.centerx:
                player.rect.right = enemy.rect.left
                knockback = -15 #Knockback to the left
            else:
                player.rect.left = enemy.rect.right
                knockback = 15 #Knockback to the right

            player.rect.x += knockback
            player.rect.y -= 6 #Knockback upwards      
  
    pygame.display.flip() #Updates the pygame window when any changes are made.
    clock.tick(FPS)

pygame.quit()
