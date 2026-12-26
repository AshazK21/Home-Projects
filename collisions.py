import pygame

def check_solid_tiles(tmx_data, tx, ty):
    
    if tx < 0 or ty < 0 or tx >= tmx_data.width or ty >= tmx_data.height:
        return False #if the tile is out of bounds, it is not solid.

    #Checks all visible layers for solid tiles
    for layer in tmx_data.visible_layers:
        if not hasattr(layer, "data"):  
            continue  #Skips any tiles that do not have any tile data
        
        #Ignore specific layers that don't need to be solid.
        if layer.name in ["Coins"]:
            continue

        gid = layer.data[ty][tx]
        if gid == 0:
            continue #if there is no tile, then to the next layer
        props = tmx_data.get_tile_properties_by_gid(gid) #Gettting the tile properties

        #Treat any solid or hazard tile as solid
        if props: 
            if props.get("solid") or props.get("hazard"):
                return True

        #Treat all other tiles as solid
        return True  

    return False