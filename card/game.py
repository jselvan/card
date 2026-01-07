from typing import List, Optional, TYPE_CHECKING
from card.zone import Zone
from card.transform import Transform

if TYPE_CHECKING:
    from card.card import Card

# Central registry for zones and cards so Card logic can query available zones
zones: List[Zone] = []
cards: List[object] = []

class Game:
    STYLE={
        'battlefield': {'color': (0, 100, 0), 'width': 0},
        'deck': {'color': (139, 69, 19), 'width': 0},
        'hand': {'color': (50, 50, 50), 'width': 0}
    }
    def __init__(self):
        self.world_transform = Transform.new(scale=1.0, rotation=0.0, tx=0.0, ty=0.0)
        self.hand_transform = Transform.new(scale=1.0, rotation=0.0, tx=0.0, ty=0.0)
        self.battlefield_zone = Zone(
            name='battlefield',
            bounds=(0, 0, 2000, 2000),
            transform=self.world_transform
        )
        self.deck_zone = Zone(
            name='deck',
            bounds=(1800, 1800, 100, 150),
            transform=self.world_transform
        )
        self.hand_zone = Zone(
            name='hand',
            bounds=(0, 400, 800, 200),
            transform=self.hand_transform
        )
        self.zones: List[Zone] = [
            self.battlefield_zone,
            self.deck_zone,
            self.hand_zone
        ]
        self.cards: List['Card'] = []
        self.drag_last: Optional[tuple[float, float]] = None
        self.handup = True

    def register_zone(self, z: Zone) -> None:
        if z not in self.zones:
            self.zones.append(z)

    def register_card(self, c) -> None:
        if c not in self.cards:
            c.game = self
            self.cards.append(c)

    def find_zone_at(self, x: float, y: float) -> Optional[Zone]:
        # return the first zone that contains the point (topmost ordering not considered)
        for z in reversed(self.zones):
            if z.contains(x, y):
                return z
        return None

    def move_card_to_zone(self, card, target: Zone) -> None:
        # remove from previous zone if any, then add to target
        if (
            getattr(card, 'zone', None) is not None 
            and card in getattr(card.zone, 'cards', [])
        ):
            try:
                card.zone.cards.remove(card)
            except ValueError:
                pass
        old_transform = card.transform
        new_transform = target.transform
        x, y = card.x, card.y
        if old_transform is not None:
            x, y = old_transform.apply_to_point(x, y)
        if new_transform is not None:
            x, y = new_transform.inverse().apply_to_point(x, y)
        target.add_card(card)
        card.x = x
        card.y = y
        

    def remove_card_from_zone(self, card) -> None:
        if (
            getattr(card, 'zone', None) is not None 
            and card in getattr(card.zone, 'cards', [])
        ):
            try:
                card.zone.cards.remove(card)
            except ValueError:
                pass
        card.zone = None
    
    def render(self, screen) -> None:
        # draw zones first
        for z in self.zones:
            z.draw(screen, self.STYLE)
        # then draw cards
        for c in self.cards:
            c.draw(screen, self.STYLE)

    def consume_event(self, event) -> None:
        for card in reversed(self.cards):
            if card.consume_event(event):
                return
        import pygame
        # on mouse move, update the transform
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.hand_zone.contains(mx, my):
                pass
            else:
                self.drag_last = (mx, my)
        elif event.type == pygame.MOUSEMOTION:
            if self.drag_last is not None:
                mx, my = event.pos
                dx = mx - self.drag_last[0]
                dy = my - self.drag_last[1]
                self.world_transform.translate(dx, dy)
                self.drag_last = (mx, my)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.drag_last = None
        elif event.type == pygame.MOUSEWHEEL:
            # zoom in/out at mouse position
            mx, my = pygame.mouse.get_pos()
            # translate to origin, scale, translate back
            self.world_transform.translate(-mx, -my)
            scale_factor = 1.1 if event.y > 0 else 0.9
            self.world_transform.scale(scale_factor)
            self.world_transform.translate(mx, my)
        # use h to translate hand zone down/up
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h:
                if self.handup:
                    self.hand_transform.translate(0, 150)
                else:
                    self.hand_transform.translate(0, -150)
                self.handup = not self.handup