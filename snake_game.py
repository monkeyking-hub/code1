import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple

pygame.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
DARK_GREEN = (0, 100, 0)
GRAY = (128, 128, 128)
GOLD = (255, 215, 0)
PINK = (255, 192, 203)

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class FoodType(Enum):
    NORMAL = 1
    GOLDEN = 2
    SPEED_BOOST = 3
    SLOW_DOWN = 4
    SHRINK = 5
#ths is nothong
@dataclass
class Food:
    x: int
    y: int
    food_type: FoodType
    timer: int = 0

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: Tuple[int, int, int]
    lifetime: int
    max_lifetime: int

class SnakeGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 72)
        self.small_font = pygame.font.Font(None, 24)
        
        self.reset_game()
        self.game_state = "menu"
        self.particles = []
        self.menu_animation_offset = 0
        
    def reset_game(self):
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.score = 0
        self.foods = []
        self.obstacles = []
        self.speed = 10
        self.base_speed = 10
        self.speed_timer = 0
        self.game_over = False
        self.particles = []
        
        self.generate_obstacles()
        self.spawn_food()
        
    def generate_obstacles(self):
        num_obstacles = random.randint(5, 10)
        for _ in range(num_obstacles):
            while True:
                x = random.randint(2, GRID_WIDTH - 3)
                y = random.randint(2, GRID_HEIGHT - 3)
                
                valid = True
                if (x, y) in self.snake:
                    valid = False
                
                for obs in self.obstacles:
                    if abs(obs[0] - x) < 2 and abs(obs[1] - y) < 2:
                        valid = False
                        break
                
                if abs(x - GRID_WIDTH // 2) < 3 and abs(y - GRID_HEIGHT // 2) < 3:
                    valid = False
                
                if valid:
                    obstacle_type = random.choice(['single', 'horizontal', 'vertical', 'block'])
                    if obstacle_type == 'single':
                        self.obstacles.append((x, y))
                    elif obstacle_type == 'horizontal':
                        for i in range(3):
                            if x + i < GRID_WIDTH - 1:
                                self.obstacles.append((x + i, y))
                    elif obstacle_type == 'vertical':
                        for i in range(3):
                            if y + i < GRID_HEIGHT - 1:
                                self.obstacles.append((x, y + i))
                    elif obstacle_type == 'block':
                        for i in range(2):
                            for j in range(2):
                                if x + i < GRID_WIDTH - 1 and y + j < GRID_HEIGHT - 1:
                                    self.obstacles.append((x + i, y + j))
                    break
    
    def spawn_food(self):
        while len(self.foods) < 3:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            
            if (x, y) not in self.snake and (x, y) not in self.obstacles:
                already_has_food = False
                for food in self.foods:
                    if food.x == x and food.y == y:
                        already_has_food = True
                        break
                
                if not already_has_food:
                    rand = random.random()
                    if rand < 0.5:
                        food_type = FoodType.NORMAL
                    elif rand < 0.65:
                        food_type = FoodType.GOLDEN
                    elif rand < 0.75:
                        food_type = FoodType.SPEED_BOOST
                    elif rand < 0.85:
                        food_type = FoodType.SLOW_DOWN
                    else:
                        food_type = FoodType.SHRINK
                    
                    self.foods.append(Food(x, y, food_type))
    
    def create_particles(self, x, y, color, count=10):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            lifetime = random.randint(20, 40)
            self.particles.append(Particle(
                x * GRID_SIZE + GRID_SIZE // 2,
                y * GRID_SIZE + GRID_SIZE // 2,
                vx, vy, color, lifetime, lifetime
            ))
    
    def update_particles(self):
        for particle in self.particles[:]:
            particle.x += particle.vx
            particle.y += particle.vy
            particle.vy += 0.2
            particle.lifetime -= 1
            
            if particle.lifetime <= 0:
                self.particles.remove(particle)
    
    def draw_particles(self):
        for particle in self.particles:
            alpha = particle.lifetime / particle.max_lifetime
            size = int(4 * alpha)
            if size > 0:
                color = tuple(int(c * alpha) for c in particle.color)
                pygame.draw.circle(self.screen, color, 
                                 (int(particle.x), int(particle.y)), size)
    
    def draw_menu(self):
        self.menu_animation_offset = (self.menu_animation_offset + 1) % 360
        
        gradient_offset = int(math.sin(self.menu_animation_offset * 0.05) * 20)
        for i in range(SCREEN_HEIGHT):
            ratio = i / SCREEN_HEIGHT
            color = (
                int(10 + ratio * 30 + gradient_offset),
                int(10 + ratio * 40 + gradient_offset),
                int(50 + ratio * 80 + gradient_offset)
            )
            pygame.draw.line(self.screen, color, (0, i), (SCREEN_WIDTH, i))
        
        for i in range(20):
            angle = self.menu_animation_offset * 0.01 + i * 0.5
            x = SCREEN_WIDTH // 2 + math.cos(angle) * 200
            y = SCREEN_HEIGHT // 2 + math.sin(angle) * 150
            size = int(5 + math.sin(angle * 2) * 3)
            alpha = int(100 + math.sin(angle * 3) * 50)
            color = (alpha, alpha, 200)
            pygame.draw.circle(self.screen, color, (int(x), int(y)), size)
        
        title_offset = int(math.sin(self.menu_animation_offset * 0.05) * 10)
        title = self.title_font.render("SNAKE GAME", True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150 + title_offset))
        
        shadow = self.title_font.render("SNAKE GAME", True, BLACK)
        shadow_rect = title_rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        subtitle = self.font.render("Classic Arcade Game", True, CYAN)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220 + title_offset))
        self.screen.blit(subtitle, subtitle_rect)
        
        button_y = 320
        button_texts = [
            ("Press SPACE to start", GREEN),
            ("Press ESC to quit", RED)
        ]
        
        for i, (text, color) in enumerate(button_texts):
            pulse = math.sin(self.menu_animation_offset * 0.1 + i) * 0.3 + 1
            button_font = pygame.font.Font(None, int(36 * pulse))
            button_text = button_font.render(text, True, color)
            button_rect = button_text.get_rect(center=(SCREEN_WIDTH // 2, button_y + i * 60))
            
            bg_rect = button_rect.inflate(40, 20)
            pygame.draw.rect(self.screen, (50, 50, 100), bg_rect, border_radius=10)
            pygame.draw.rect(self.screen, color, bg_rect, 2, border_radius=10)
            self.screen.blit(button_text, button_rect)
        
        features_y = 500
        features = [
            "🍎 Multiple Food Types  🧱 Random Obstacles  ⚡ Special Effects",
        ]
        for i, feature in enumerate(features):
            feature_text = self.small_font.render(feature, True, WHITE)
            feature_rect = feature_text.get_rect(center=(SCREEN_WIDTH // 2, features_y + i * 30))
            self.screen.blit(feature_text, feature_rect)
        
        legend_y = 570
        legend_items = [
            ("🟢 Normal food +1", GREEN),
            ("🟡 Golden food +3", GOLD),
            ("🔵 Speed boost food", CYAN),
            ("🟣 Slow down food", PURPLE),
            ("🟠 Shrink food -1", ORANGE)
        ]
        
        item_width = SCREEN_WIDTH // len(legend_items)
        for i, (text, color) in enumerate(legend_items):
            legend_text = self.small_font.render(text, True, color)
            legend_rect = legend_text.get_rect(center=(item_width * i + item_width // 2, legend_y))
            self.screen.blit(legend_text, legend_rect)
    
    def handle_menu_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.game_state = "playing"
                    self.reset_game()
                elif event.key == pygame.K_ESCAPE:
                    return False
        return True
    
    def handle_game_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and self.direction != Direction.DOWN:
                    self.next_direction = Direction.UP
                elif event.key == pygame.K_DOWN and self.direction != Direction.DOWN:
                    self.next_direction = Direction.DOWN
                elif event.key == pygame.K_LEFT and self.direction != Direction.RIGHT:
                    self.next_direction = Direction.LEFT
                elif event.key == pygame.K_RIGHT and self.direction != Direction.LEFT:
                    self.next_direction = Direction.RIGHT
                elif event.key == pygame.K_ESCAPE:
                    self.game_state = "menu"
                elif event.key == pygame.K_r and self.game_over:
                    self.reset_game()
                    self.game_over = False
        return True
    
    def update_game(self):
        if self.game_over:
            return
        
        if self.speed_timer > 0:
            self.speed_timer -= 1
            if self.speed_timer == 0:
                self.speed = self.base_speed
        
        if self.direction == Direction.UP and self.next_direction != Direction.DOWN:
            self.direction = self.next_direction
        elif self.direction == Direction.DOWN and self.next_direction != Direction.UP:
            self.direction = self.next_direction
        elif self.direction == Direction.LEFT and self.next_direction != Direction.RIGHT:
            self.direction = self.next_direction
        elif self.direction == Direction.RIGHT and self.next_direction != Direction.LEFT:
            self.direction = self.next_direction
        
        head_x, head_y = self.snake[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)
        
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT or
            new_head in self.snake or
            new_head in self.obstacles):
            self.game_over = True
            self.create_particles(new_head[0], new_head[1], RED, 30)
            return
        
        self.snake.insert(0, new_head)
        
        food_eaten = None
        for food in self.foods:
            if new_head[0] == food.x and new_head[1] == food.y:
                food_eaten = food
                break
        
        if food_eaten:
            self.foods.remove(food_eaten)
            
            if food_eaten.food_type == FoodType.NORMAL:
                self.score += 1
                self.create_particles(food_eaten.x, food_eaten.y, GREEN, 15)
            elif food_eaten.food_type == FoodType.GOLDEN:
                self.score += 3
                for _ in range(2):
                    self.snake.append(self.snake[-1])
                self.create_particles(food_eaten.x, food_eaten.y, GOLD, 25)
            elif food_eaten.food_type == FoodType.SPEED_BOOST:
                self.speed = min(20, self.speed + 5)
                self.speed_timer = 150
                self.score += 1
                self.create_particles(food_eaten.x, food_eaten.y, CYAN, 20)
            elif food_eaten.food_type == FoodType.SLOW_DOWN:
                self.speed = max(5, self.speed - 3)
                self.speed_timer = 150
                self.score += 1
                self.create_particles(food_eaten.x, food_eaten.y, PURPLE, 20)
            elif food_eaten.food_type == FoodType.SHRINK:
                if len(self.snake) > 3:
                    self.snake.pop()
                    self.snake.pop()
                self.score += 2
                self.create_particles(food_eaten.x, food_eaten.y, ORANGE, 20)
            
            self.spawn_food()
        else:
            self.snake.pop()
        
        self.update_particles()
    
    def draw_game(self):
        self.screen.fill(BLACK)
        
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, (30, 30, 30), (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, (30, 30, 30), (0, y), (SCREEN_WIDTH, y))
        
        for obstacle in self.obstacles:
            x, y = obstacle
            rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(self.screen, GRAY, rect)
            pygame.draw.rect(self.screen, WHITE, rect, 1)
            
            inner_rect = rect.inflate(-6, -6)
            pygame.draw.rect(self.screen, (100, 100, 100), inner_rect)
        
        for food in self.foods:
            x, y = food.x, food.y
            center_x = x * GRID_SIZE + GRID_SIZE // 2
            center_y = y * GRID_SIZE + GRID_SIZE // 2
            
            if food.food_type == FoodType.NORMAL:
                pygame.draw.circle(self.screen, RED, (center_x, center_y), GRID_SIZE // 2 - 2)
                pygame.draw.circle(self.screen, (255, 100, 100), (center_x - 2, center_y - 2), 3)
            elif food.food_type == FoodType.GOLDEN:
                pygame.draw.circle(self.screen, GOLD, (center_x, center_y), GRID_SIZE // 2)
                pygame.draw.circle(self.screen, YELLOW, (center_x, center_y), GRID_SIZE // 2 - 3)
                pygame.draw.circle(self.screen, GOLD, (center_x, center_y), GRID_SIZE // 2 - 6)
            elif food.food_type == FoodType.SPEED_BOOST:
                points = [
                    (center_x, center_y - GRID_SIZE // 2),
                    (center_x + GRID_SIZE // 2, center_y + GRID_SIZE // 2),
                    (center_x, center_y + GRID_SIZE // 4),
                    (center_x - GRID_SIZE // 2, center_y + GRID_SIZE // 2)
                ]
                pygame.draw.polygon(self.screen, CYAN, points)
            elif food.food_type == FoodType.SLOW_DOWN:
                pygame.draw.circle(self.screen, PURPLE, (center_x, center_y), GRID_SIZE // 2 - 2)
                pygame.draw.circle(self.screen, PINK, (center_x, center_y), GRID_SIZE // 2 - 5)
            elif food.food_type == FoodType.SHRINK:
                pygame.draw.rect(self.screen, ORANGE, 
                               (x * GRID_SIZE + 2, y * GRID_SIZE + 2, 
                                GRID_SIZE - 4, GRID_SIZE - 4))
        
        for i, segment in enumerate(self.snake):
            x, y = segment
            rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            
            if i == 0:
                pygame.draw.rect(self.screen, DARK_GREEN, rect, border_radius=5)
                pygame.draw.rect(self.screen, GREEN, rect.inflate(-4, -4), border_radius=3)
                
                eye_offset = 4
                if self.direction == Direction.UP:
                    eye1 = (x * GRID_SIZE + 6, y * GRID_SIZE + eye_offset)
                    eye2 = (x * GRID_SIZE + 14, y * GRID_SIZE + eye_offset)
                elif self.direction == Direction.DOWN:
                    eye1 = (x * GRID_SIZE + 6, y * GRID_SIZE + GRID_SIZE - eye_offset)
                    eye2 = (x * GRID_SIZE + 14, y * GRID_SIZE + GRID_SIZE - eye_offset)
                elif self.direction == Direction.LEFT:
                    eye1 = (x * GRID_SIZE + eye_offset, y * GRID_SIZE + 6)
                    eye2 = (x * GRID_SIZE + eye_offset, y * GRID_SIZE + 14)
                else:
                    eye1 = (x * GRID_SIZE + GRID_SIZE - eye_offset, y * GRID_SIZE + 6)
                    eye2 = (x * GRID_SIZE + GRID_SIZE - eye_offset, y * GRID_SIZE + 14)
                
                pygame.draw.circle(self.screen, WHITE, eye1, 2)
                pygame.draw.circle(self.screen, WHITE, eye2, 2)
            else:
                brightness = 255 - min(i * 3, 100)
                color = (0, brightness, 0)
                pygame.draw.rect(self.screen, color, rect, border_radius=3)
        
        self.draw_particles()
        
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        length_text = self.font.render(f"Length: {len(self.snake)}", True, WHITE)
        self.screen.blit(length_text, (10, 50))
        
        speed_text = self.small_font.render(f"Speed: {self.speed}", True, CYAN if self.speed_timer > 0 else WHITE)
        self.screen.blit(speed_text, (10, 90))
        
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.title_font.render("GAME OVER!", True, RED)
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(game_over_text, game_over_rect)
            
            final_score_text = self.font.render(f"Final Score: {self.score}", True, GOLD)
            final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.screen.blit(final_score_text, final_score_rect)
            
            restart_text = self.font.render("Press R to restart | Press ESC to return to menu", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
            self.screen.blit(restart_text, restart_rect)
    
    def run(self):
        running = True
        while running:
            if self.game_state == "menu":
                running = self.handle_menu_input()
                self.draw_menu()
            elif self.game_state == "playing":
                running = self.handle_game_input()
                self.update_game()
                self.draw_game()
            
            pygame.display.flip()
            self.clock.tick(self.speed if self.game_state == "playing" else 30)
        
        pygame.quit()

if __name__ == "__main__":
    game = SnakeGame()
    game.run()
