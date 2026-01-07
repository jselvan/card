import pygame
from typing import Literal, Optional, TYPE_CHECKING
import math
from transitions import Machine
from card.zone import Zone

if TYPE_CHECKING:
    from card.game import Game

class Card:
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y
        self.width = 100
        self.height = 150
        self.rotation = 0
        self.zone: Optional['Zone'] = None
        self.img = 'assets/brainstorm.jpg'
        self.state: Literal['idle', 'selected', 'dragging'] = 'idle'
        self.game: Optional['Game'] = None
        self.fsm = Machine(model=self, states=['idle', 'selected', 'dragging'], initial='idle')
        self.fsm.add_transition(trigger='select', source='idle', dest='selected')
        self.fsm.add_transition(trigger='deselect', source='selected', dest='idle')
        self.fsm.add_transition(trigger='pick_up', source=['idle', 'selected'], dest='dragging', before='on_pick_up')
        self.fsm.add_transition(trigger='put_down', source='dragging', dest='selected', after='on_put_down')
        self.fsm.add_transition(trigger='rotate', source=['selected', 'dragging'], dest=None, after='do_rotate')
        self.fsm.add_transition(trigger='flip', source=['selected', 'dragging'], dest=None, after='do_flip')
    def do_rotate(self, angle=90):
        self.rotation = self.rotation + angle % 360
    def do_flip(self):
        self.img = 'assets/cardback.webp' if self.img == 'assets/brainstorm.jpg' else 'assets/brainstorm.jpg'
    def get_surface(self, style=None):
        transform = self.transform
        image = pygame.image.load(self.img)
        width, height = self.width, self.height
        if transform is not None:
            # apply scaling from transform to width and height
            scale_x = math.sqrt(transform.affine[0][0]**2 + transform.affine[1][0]**2)
            scale_y = math.sqrt(transform.affine[0][1]**2 + transform.affine[1][1]**2)
            width = int(self.width * scale_x)
            height = int(self.height * scale_y)
        image = pygame.transform.scale(image, (width, height))
        BORDER_SIZE = 5
        if self.state in ('selected', 'dragging'):
            surf = pygame.Surface((width + BORDER_SIZE*2, height + BORDER_SIZE*2))
            colour = (255, 255, 0) if self.state == 'selected' else (0, 255, 255)
            surf.fill(colour)
            surf.blit(image, (BORDER_SIZE, BORDER_SIZE))
        else:
            surf = pygame.Surface((width, height))
            surf.blit(image, (0, 0))
        surf = pygame.transform.rotate(surf, self.rotation)
        return surf
    @property
    def transform(self):
        if self.zone is not None and self.zone.transform is not None:
            return self.zone.transform
    def draw(self, screen, style=None):
        transform = self.transform
        surf = self.get_surface(style=style)
        x, y = self.x, self.y
        if transform is not None:
            x, y = transform.apply_to_point(x, y)
        rect = surf.get_rect(center=(x, y))
        screen.blit(surf, rect.topleft)
    def mouse_hit_test(self, pos):
        return self.x - self.width//2 <= pos[0] <= self.x + self.width//2 and self.y - self.height//2 <= pos[1] <= self.y + self.height//2
    def on_pick_up(self, pos):
        self.drag_last = pos
    def on_put_down(self, pos):
        x, y = pos
        if self.game is None:
            return
        z = self.game.find_zone_at(x, y)
        if z is not None:
            self.game.move_card_to_zone(self, z)
        else:
            pass
    def consume_event(self, event) -> bool:
        lmb = event.button == 1 if hasattr(event, 'button') else False
        mx, my = event.pos if hasattr(event, 'pos') else (0, 0)
        if self.transform is not None:
            # map mouse position to local card coords
            inv_transform = self.transform.inverse()
            mx, my = inv_transform.apply_to_point(mx, my)

        if event.type == pygame.MOUSEBUTTONDOWN and lmb:
            if self.mouse_hit_test((mx, my)):
                if self.fsm.get_transitions(trigger='pick_up', source=self.state):
                    self.pick_up((mx, my))
                return True
            else:
                if self.fsm.get_transitions(trigger='deselect', source=self.state):
                    self.deselect()
                return False
        elif event.type == pygame.MOUSEMOTION and self.state == 'dragging':
            dx, dy = mx - self.drag_last[0], my - self.drag_last[1]
            self.x += dx
            self.y += dy
            self.drag_last = (mx, my)
            return True
        elif event.type == pygame.MOUSEBUTTONUP and lmb and self.fsm.get_transitions(trigger='put_down', source=self.state):
            # pass global mouse position so on_put_down can test zones
            self.put_down(event.pos)
            return True
        elif event.type == pygame.KEYDOWN:
            can_rotate = self.fsm.get_transitions(trigger='rotate', source=self.state)
            if can_rotate and event.key == pygame.K_e:
                self.rotate(-90)
                return True
            elif can_rotate and event.key == pygame.K_q:
                self.rotate(90)
                return True
            can_flip = self.fsm.get_transitions(trigger='flip', source=self.state)
            if can_flip and event.key == pygame.K_f:
                self.flip()
                return True
            can_to_hand = self.fsm.get_transitions(trigger='to_hand', source=self.state)
            if can_to_hand and event.key == pygame.K_h:
                self.to_hand()
                return True
            return False
        else:
            return False
