"""
Simple Flappy Bird clone in a single file using pygame.
- No external assets required (draws shapes).
- Controls: SPACE to flap, R to restart, ESC or close window to quit.
- Requires: Python 3.x and pygame (pip install pygame)

Save this file as `flappy_bird.py` and run: python flappy_bird.py
"""

import pygame
import sys
import random

# Window settings
WIDTH, HEIGHT = 400, 600
FPS = 60

# Bird settings
BIRD_X = 80
BIRD_RADIUS = 16
FLAP_STRENGTH = -9
GRAVITY = 0.5
MAX_DROP_SPEED = 12

# Pipe settings
PIPE_WIDTH = 70
PIPE_GAP = 150
PIPE_SPEED = 3
SPAWN_PIPE_EVENT = pygame.USEREVENT + 1
PIPE_SPAWN_INTERVAL = 1500  # ms

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY = (135, 206, 235)
GREEN = (34, 139, 34)
BROWN = (120, 72, 0)

pygame.init()
pygame.display.set_caption("Flappy Bird - Single File (no assets)")
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
CLOCK = pygame.time.Clock()
FONT = pygame.font.SysFont(None, 36)
SMALL_FONT = pygame.font.SysFont(None, 24)


def draw_text(surface, text, pos, font=FONT, color=WHITE):
    img = font.render(text, True, color)
    surface.blit(img, pos)


class Bird:
    def __init__(self):
        self.x = BIRD_X
        self.y = HEIGHT // 2
        self.vel = 0
        self.radius = BIRD_RADIUS
        self.alive = True

    def flap(self):
        self.vel = FLAP_STRENGTH

    def update(self):
        self.vel += GRAVITY
        if self.vel > MAX_DROP_SPEED:
            self.vel = MAX_DROP_SPEED
        self.y += self.vel
        # Keep inside screen (but dying if hits ground/ceiling handled in game)
        if self.y < 0:
            self.y = 0
            self.vel = 0

    def draw(self, surface):
        # simple body
        pygame.draw.circle(surface, (255, 215, 0), (int(self.x), int(self.y)), self.radius)
        # eye
        pygame.draw.circle(surface, BLACK, (int(self.x + 6), int(self.y - 4)), 3)

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)


class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = PIPE_WIDTH
        # random gap center
        self.gap_y = random.randint(100, HEIGHT - 100)
        self.passed = False

    def update(self):
        self.x -= PIPE_SPEED

    def draw(self, surface):
        top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y - PIPE_GAP // 2)
        bottom_rect = pygame.Rect(self.x, self.gap_y + PIPE_GAP // 2, self.width, HEIGHT - (self.gap_y + PIPE_GAP // 2))
        pygame.draw.rect(surface, GREEN, top_rect)
        pygame.draw.rect(surface, GREEN, bottom_rect)
        # pipe rim for a little style
        pygame.draw.rect(surface, BROWN, (self.x - 4, max(0, self.gap_y - PIPE_GAP // 2 - 8), self.width + 8, 8))
        pygame.draw.rect(surface, BROWN, (self.x - 4, min(HEIGHT, self.gap_y + PIPE_GAP // 2), self.width + 8, 8))

    def collides_with(self, rect):
        top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y - PIPE_GAP // 2)
        bottom_rect = pygame.Rect(self.x, self.gap_y + PIPE_GAP // 2, self.width, HEIGHT - (self.gap_y + PIPE_GAP // 2))
        return rect.colliderect(top_rect) or rect.colliderect(bottom_rect)


class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.bird = Bird()
        self.pipes = []
        self.score = 0
        self.running = True
        self.game_over = False
        pygame.time.set_timer(SPAWN_PIPE_EVENT, PIPE_SPAWN_INTERVAL)

    def spawn_pipe(self):
        pipe = Pipe(WIDTH + 10)
        self.pipes.append(pipe)

    def update(self):
        if not self.game_over:
            self.bird.update()
            # spawn initial pipe if none
            if not self.pipes:
                self.spawn_pipe()

            for pipe in list(self.pipes):
                pipe.update()
                # scoring
                if not pipe.passed and pipe.x + pipe.width < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                # remove off-screen
                if pipe.x + pipe.width < -50:
                    self.pipes.remove(pipe)

            # collisions
            bird_rect = self.bird.get_rect()
            # ground / ceiling
            if self.bird.y + self.bird.radius >= HEIGHT - 0:
                self.game_over = True
                self.bird.alive = False
            if self.bird.y - self.bird.radius <= 0:
                # hitting top - small penalty
                self.bird.y = self.bird.radius
                self.bird.vel = 0

            for pipe in self.pipes:
                if pipe.collides_with(bird_rect):
                    self.game_over = True
                    self.bird.alive = False

    def draw(self, surface):
        surface.fill(SKY)
        # ground
        pygame.draw.rect(surface, (200, 180, 120), (0, HEIGHT - 50, WIDTH, 50))
        # draw pipes
        for pipe in self.pipes:
            pipe.draw(surface)
        # draw bird
        self.bird.draw(surface)
        # score
        draw_text(surface, f"Score: {self.score}", (10, 10), FONT, BLACK)

        if self.game_over:
            draw_text(surface, "GAME OVER", (WIDTH // 2 - 90, HEIGHT // 2 - 40), FONT, BLACK)
            draw_text(surface, "Press R to restart", (WIDTH // 2 - 110, HEIGHT // 2 + 10), SMALL_FONT, BLACK)

    def flap(self):
        if not self.game_over:
            self.bird.flap()


def main():
    game = Game()

    while True:
        dt = CLOCK.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    game.flap()
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            elif event.type == SPAWN_PIPE_EVENT:
                if not game.game_over:
                    game.spawn_pipe()

        game.update()
        game.draw(SCREEN)
        pygame.display.flip()


if __name__ == '__main__':
    main()
