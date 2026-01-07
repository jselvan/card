from typing import Tuple, Optional
from card.transform import Transform
import pygame


class Zone:
    def __init__(self, name: str, bounds: Tuple[float, float, float, float], transform: Optional[Transform] = None):
        self.name = name
        self.bounds = bounds
        self.transform = transform
        self.cards = []
    def _contains_no_transform(self, x, y):
        bx, by, bw, bh = self.bounds
        return bx <= x <= bx + bw and by <= y <= by + bh
    def contains(self, x, y):
        if self.transform is not None:
            x, y = self.transform.inverse().apply_to_point(x, y)
        return self._contains_no_transform(x, y)
    def draw(self, screen, style=None):
        if style is None:
            style = {}
        style = style.get(self.name, style)
        color = style.get('color', (0, 255, 0) if self.transform is None else (0, 0, 255))
        width = style.get('width', 2)
        bx, by, bw, bh = self.bounds
        if self.transform is None:
            pygame.draw.rect(screen, color, (bx, by, bw, bh), width)
        else:
            corners = [
                self.transform.apply_to_point(bx, by),
                self.transform.apply_to_point(bx + bw, by),
                self.transform.apply_to_point(bx + bw, by + bh),
                self.transform.apply_to_point(bx, by + bh)
            ]
            pygame.draw.polygon(screen, color, corners, width)
    def add_card(self, card):
        card.zone = self
        self.cards.append(card)

    def remove_card(self, card):
        if card in self.cards:
            self.cards.remove(card)
            card.zone = None


class Hand(Zone):
    # hand is a special zone that holds cards in a row
    def __init__(self, 
        name: str, 
        bounds: Tuple[float, float, float, float], 
        transform: Optional[Transform] = None, 
    ):
        super().__init__(name, bounds, transform)
        self.handsize = 0
