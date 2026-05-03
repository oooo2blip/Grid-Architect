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
                x, y = event.pos
                
                clicked_tech = ui.get_clicked_tech(x, y)
                if clicked_tech:
                    success, message = game.unlock_tech(clicked_tech)
                    game.show_message(message)
                    continue
                
                clicked_upgrade = ui.get_clicked_upgrade_button(x, y)
                if clicked_upgrade:
                    if game.selected_tile_position:
                        row, col = game.selected_tile_position
                        success, message = game.upgrade_tile(row, col)
                        game.show_message(message)
                    continue
                
                clicked_tech_toggle = ui.get_clicked_tech_toggle(x, y)
                if clicked_tech_toggle:
                    game.show_tech_panel = not game.show_tech_panel
                    continue
                
                if event.button == 1:
                    clicked_tile = ui.get_clicked_tile_type(x, y)
                    if clicked_tile:
                        game.selected_tile_type = clicked_tile
                        game.selected_tile_position = None
                        game.show_message(f"已选择: {game.get_selected_tile_name()}")
                    else:
                        grid_pos = ui.screen_to_grid(x, y)
                        if grid_pos:
                            row, col = grid_pos
                            existing_tile = game.grid.get_tile(row, col)
                            if existing_tile and not existing_tile.is_empty:
                                game.select_tile_position(row, col)
                                game.show_message(f"选中 {existing_tile.name} Lv.{existing_tile.level}")
                            elif game.selected_tile_type:
                                success, message = game.place_tile(row, col, game.selected_tile_type)
                                game.show_message(message)
                
                elif event.button == 3:
                    grid_pos = ui.screen_to_grid(x, y)
                    if grid_pos:
                        row, col = grid_pos
                        existing_tile = game.grid.get_tile(row, col)
                        if existing_tile and not existing_tile.is_empty:
                            game.select_tile_position(row, col)
                            game.show_message(f"选中 {existing_tile.name} Lv.{existing_tile.level}")
        
        ui.render()
        
        clock.tick(60)
    
    ui.quit()
    sys.exit()


if __name__ == "__main__":
    main()
