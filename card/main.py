from card.card import Card
from card.game import Game


import pygame

def main():
    game = Game()
    cards = [Card(50, 75), Card(200, 75), Card(350, 75)]
    for card in cards:
        game.register_card(card)
        game.battlefield_zone.add_card(card)
    pygame.init()
    running = True
    screen = pygame.display.set_mode((800, 600))
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            game.consume_event(event)

        screen.fill((0, 0, 0))
        game.render(screen)
        pygame.display.flip()

if __name__ == "__main__":
    main()