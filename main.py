import pygame
import random
from pygame.locals import *

# size of each grid block (snake segment / apple)
SIZE = 40


class Apple:
    """Apple that appears on the grid. Positioned on SIZE-aligned coordinates."""

    def __init__(self, parent_screen, width, height):
        # Load image once when apple is created
        self.image = pygame.image.load("resources/apple.jpg").convert()
        self.parent_screen = parent_screen
        self.width = width
        self.height = height

        # Place the apple at a valid random grid cell on creation
        self.move()

    def draw(self):
        """Draw apple on the game surface."""
        self.parent_screen.blit(self.image, (self.x, self.y))

    def move(self):
        """Move apple to a random grid-aligned position based on screen size."""
        max_x = max(0, (self.width // SIZE) - 1)
        max_y = max(0, (self.height // SIZE) - 1)
        self.x = random.randint(0, max_x) * SIZE
        self.y = random.randint(0, max_y) * SIZE


class Snake:
    """Simple snake made of blocks. Uses two parallel lists for x and y coords."""

    def __init__(self, parent_screen, length):
        self.length = length
        self.parent_screen = parent_screen
        self.block = pygame.image.load("resources/block.jpg").convert()

        # Initialize coordinates. All segments start stacked at (SIZE, SIZE).
        # This is simple and works for small starting lengths.
        self.x = [SIZE] * length
        self.y = [SIZE] * length

        # initial movement direction
        self.direction = "down"

    def increase_length(self):
        """Append a new segment off-screen (will follow on next move)."""
        self.length += 1
        self.x.append(-1)
        self.y.append(-1)

    # Direction setters (called on keypress)
    def move_left(self):
        if self.direction != "right":  # prevent immediate reverse
            self.direction = "left"

    def move_right(self):
        if self.direction != "left":
            self.direction = "right"

    def move_up(self):
        if self.direction != "down":
            self.direction = "up"

    def move_down(self):
        if self.direction != "up":
            self.direction = "down"

    def walk(self):
        """Advance the snake by one grid step in the current direction."""
        # Move body segments to follow the previous segment
        for i in range(self.length - 1, 0, -1):
            self.x[i] = self.x[i - 1]
            self.y[i] = self.y[i - 1]

        # Move head based on direction
        if self.direction == "left":
            self.x[0] -= SIZE
        elif self.direction == "right":
            self.x[0] += SIZE
        elif self.direction == "up":
            self.y[0] -= SIZE
        elif self.direction == "down":
            self.y[0] += SIZE

        # Draw the snake after updating positions
        self.draw()

    def draw(self):
        """Draw each segment of the snake on the parent surface."""
        for i in range(self.length):
            self.parent_screen.blit(self.block, (self.x[i], self.y[i]))


class Game:
    """Main game controller: initialization, loop, rendering and collision logic."""

    def __init__(self):
        # Initialize pygame modules
        pygame.init()
        pygame.mixer.init()  # initialize mixer before loading/playing music

        # Get current display resolution and create a fullscreen window
        info = pygame.display.Info()
        self.width, self.height = info.current_w, info.current_h
        self.surface = pygame.display.set_mode(
            (self.width, self.height), pygame.FULLSCREEN
        )
        pygame.display.set_caption("Snake")

        # Use a clock for smooth frame control
        self.clock = pygame.time.Clock()

        # Load and scale background once (avoid reloading every frame)
        self.bg_image = pygame.image.load("resources/background.jpg").convert()
        self.bg_image = pygame.transform.scale(self.bg_image, (self.width, self.height))

        # Create game objects
        self.snake = Snake(self.surface, 1)
        self.apple = Apple(self.surface, self.width, self.height)

        # Start background music (loop)
        self.play_background_music()

    def is_collision(self, x1, y1, x2, y2):
        """Return True when (x1,y1) collides with a SIZE x SIZE box at (x2,y2)."""
        return x1 >= x2 and x1 < x2 + SIZE and y1 >= y2 and y1 < y2 + SIZE

    def play_background_music(self):
        """Load and start background music. File should exist in resources/."""
        try:
            pygame.mixer.music.load("resources/bg_music_1.mp3")
            pygame.mixer.music.play(-1)  # loop indefinitely
        except Exception:
            # Fail silently if file missing; game still playable.
            print("Warning: background music file not found or could not be loaded.")

    def play_sound(self, sound_name):
        """Play a one-off sound effect from resources/ (e.g. 'ding', 'crash')."""
        try:
            s = pygame.mixer.Sound(f"resources/{sound_name}.mp3")
            s.play()
        except Exception:
            print(f"Warning: sound {sound_name} not found or couldn't be played.")

    def render_background(self):
        """Draw the pre-scaled background image once per frame."""
        self.surface.blit(self.bg_image, (0, 0))

    def play(self):
        """Single frame: update positions, draw, and handle collisions."""
        # Draw background first
        self.render_background()

        # Update and draw snake + apple + score
        self.snake.walk()
        self.apple.draw()
        self.display_score()

        # Present the frame to the screen
        pygame.display.flip()

        # Check collision between snake head and apple
        if self.is_collision(
            self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y
        ):
            self.play_sound("ding")
            self.snake.increase_length()
            self.apple.move()

        # Check collision with self (starting from segment index 3)
        for i in range(3, self.snake.length):
            if self.is_collision(
                self.snake.x[0], self.snake.y[0], self.snake.x[i], self.snake.y[i]
            ):
                self.play_sound("crash")
                raise Exception("Game Over")

        # Check collision with walls (dynamic based on screen size)
        if (
            self.snake.x[0] < 0
            or self.snake.x[0] >= self.width
            or self.snake.y[0] < 0
            or self.snake.y[0] >= self.height
        ):
            self.play_sound("crash")
            raise Exception("Game Over")

    def show_game_over(self):
        """Display game over screen and wait for Enter (restart) or Escape (quit)."""
        self.render_background()
        font = pygame.font.SysFont("arial", 36)
        line1 = font.render(
            f"Game Over! Your score is {self.snake.length}", True, (255, 255, 255)
        )
        line2 = font.render(
            "Press Enter to play again, or Escape to quit", True, (255, 255, 255)
        )

        # Position text roughly centered
        self.surface.blit(line1, (self.width // 4, self.height // 2 - 40))
        self.surface.blit(line2, (self.width // 4, self.height // 2 + 10))
        pygame.display.flip()

        # Pause music while user decides
        try:
            pygame.mixer.music.pause()
        except Exception:
            pass

        # Wait here until user presses Enter or Escape (or closes window)
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == KEYDOWN:
                    if event.key == K_RETURN:
                        # Reset game and resume music
                        self.reset()
                        try:
                            pygame.mixer.music.unpause()
                        except Exception:
                            pass
                        waiting = False
                        return
                    elif event.key == K_ESCAPE:
                        pygame.quit()
                        exit()
                elif event.type == QUIT:
                    pygame.quit()
                    exit()
            # small delay so this loop doesn't eat 100% CPU
            self.clock.tick(10)

    def display_score(self):
        """Render the score at the top-right corner."""
        font = pygame.font.SysFont("arial", 30)
        score = font.render(f"Score: {self.snake.length}", True, (255, 255, 255))
        # place with some margin from top-right
        self.surface.blit(score, (self.width - 200, 10))

    def reset(self):
        """Reset snake and apple to start a new game."""
        self.snake = Snake(self.surface, 1)
        self.apple = Apple(self.surface, self.width, self.height)

    def run(self):
        """Main loop: event handling, frame updates and dynamic speed control."""
        running = True
        pause = False

        while running:
            # Event handling
            for event in pygame.event.get():
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:  # exit game
                        running = False
                    elif event.key == K_RETURN:  # resume/unpause
                        pause = False
                        try:
                            pygame.mixer.music.unpause()
                        except Exception:
                            pass
                    elif (
                        not pause
                    ):  # movement keys are ignored while paused / on game over screen
                        if event.key == K_UP:
                            self.snake.move_up()
                        elif event.key == K_DOWN:
                            self.snake.move_down()
                        elif event.key == K_LEFT:
                            self.snake.move_left()
                        elif event.key == K_RIGHT:
                            self.snake.move_right()

                elif event.type == QUIT:
                    running = False

            # Single-frame update and collision handling
            try:
                if not pause:
                    self.play()
            except Exception:
                # When play() raises (Game Over), show the game over screen, wait for user input
                self.show_game_over()
                # show_game_over will call reset() if the user pressed Enter,
                # or quit the app if user pressed Escape.

            # Dynamic FPS based on snake length:
            # original code used a decreasing sleep; we compute an FPS from that delay
            delay = max(0.05, 0.15 - (self.snake.length * 0.005))
            fps = max(1, int(round(1.0 / delay)))
            self.clock.tick(fps)

        # Clean exit
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
