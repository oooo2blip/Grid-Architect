import pygame
import sys
from game import Game
from ui import UI
from tiles import TileType
from config import TICK_INTERVAL


def main():
    game = Game()
    ui = UI(game)
    ui.initialize()
    
    clock = pygame.time.Clock()
    TICK_EVENT = pygame.USEREVENT + 1
    
    pygame.time.set_timer(TICK_EVENT, TICK_INTERVAL)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == TICK_EVENT:
                game.tick()
            
            elif event.type == pygame.MOUSEMOTION:
                x, y = event.pos
                ui.update_hover(x, y)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    x, y = event.pos
                    
                    clicked_tile = ui.get_clicked_tile_type(x, y)
                    if clicked_tile:
                        game.selected_tile_type = clicked_tile
                        game.show_message(f"已选择: {game.get_selected_tile_name()}")
                    else:
                        grid_pos = ui.screen_to_grid(x, y)
                        if grid_pos and game.selected_tile_type:
                            row, col = grid_pos
                            success, message = game.place_tile(row, col, game.selected_tile_type)
                            game.show_message(message)
        
        ui.render()
        
        clock.tick(60)
    
    ui.quit()
    sys.exit()


if __name__ == "__main__":
    main()
