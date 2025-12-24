"""
贪吃蛇游戏核心逻辑
"""
import pygame
import random
from enum import Enum
from typing import Tuple, List, Optional

# 游戏配置
GRID_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 30
WINDOW_WIDTH = GRID_WIDTH * GRID_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * GRID_SIZE

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
DARK_GREEN = (0, 200, 0)
GRAY = (128, 128, 128)


class Direction(Enum):
    """方向枚举"""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class SnakeGame:
    """贪吃蛇游戏类"""
    
    def __init__(self):
        self.grid_width = GRID_WIDTH
        self.grid_height = GRID_HEIGHT
        self.reset()
        
    def reset(self):
        """重置游戏状态"""
        # 蛇的初始位置（从中间开始）
        center_x = self.grid_width // 2
        center_y = self.grid_height // 2
        self.snake = [
            (center_x, center_y),
            (center_x - 1, center_y),
            (center_x - 2, center_y)
        ]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.food = self._generate_food()
        self.score = 0
        self.game_over = False
        self.steps = 0
        self.max_steps_without_food = 200  # 防止AI无限循环
        
    def _generate_food(self) -> Tuple[int, int]:
        """生成食物位置"""
        while True:
            food = (
                random.randint(0, self.grid_width - 1),
                random.randint(0, self.grid_height - 1)
            )
            if food not in self.snake:
                return food
    
    def get_state(self) -> dict:
        """获取当前游戏状态"""
        return {
            'snake': self.snake.copy(),
            'food': self.food,
            'direction': self.direction,
            'score': self.score,
            'game_over': self.game_over,
            'grid_size': (self.grid_width, self.grid_height)
        }
    
    def step(self, action: Optional[Direction] = None) -> Tuple[dict, int, bool]:
        """
        执行一步游戏
        
        Args:
            action: 动作方向，如果为None则使用当前方向
            
        Returns:
            (state, reward, done): 状态、奖励、是否结束
        """
        if self.game_over:
            return self.get_state(), -10, True
        
        # 更新方向
        if action is not None:
            # 防止反向移动
            if not self._is_opposite_direction(action, self.direction):
                self.next_direction = action
        
        self.direction = self.next_direction
        
        # 移动蛇头
        head_x, head_y = self.snake[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)
        
        # 检查碰撞
        if self._check_collision(new_head):
            self.game_over = True
            return self.get_state(), -10, True
        
        self.snake.insert(0, new_head)
        
        # 检查是否吃到食物
        reward = 0
        if new_head == self.food:
            self.score += 1
            reward = 10
            self.food = self._generate_food()
            self.steps = 0
        else:
            self.snake.pop()  # 移除尾部
            self.steps += 1
            # 如果太久没吃到食物，给予负奖励
            if self.steps >= self.max_steps_without_food:
                self.game_over = True
                return self.get_state(), -5, True
        
        # 小奖励：向食物方向移动
        if self._distance_to_food(new_head) < self._distance_to_food(self.snake[1] if len(self.snake) > 1 else new_head):
            reward += 0.1
        else:
            reward -= 0.1
        
        done = self.game_over
        return self.get_state(), reward, done
    
    def _check_collision(self, pos: Tuple[int, int]) -> bool:
        """检查碰撞"""
        x, y = pos
        
        # 检查边界
        if x < 0 or x >= self.grid_width or y < 0 or y >= self.grid_height:
            return True
        
        # 检查自身碰撞
        if pos in self.snake:
            return True
        
        return False
    
    def _is_opposite_direction(self, dir1: Direction, dir2: Direction) -> bool:
        """检查两个方向是否相反"""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT
        }
        return opposites.get(dir1) == dir2
    
    def _distance_to_food(self, pos: Tuple[int, int]) -> float:
        """计算到食物的距离"""
        return abs(pos[0] - self.food[0]) + abs(pos[1] - self.food[1])
    
    def get_available_actions(self) -> List[Direction]:
        """获取可用的动作（排除反向）"""
        all_directions = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
        return [d for d in all_directions if not self._is_opposite_direction(d, self.direction)]
    
    def render(self, screen: pygame.Surface):
        """渲染游戏画面"""
        screen.fill(BLACK)
        
        # 绘制网格
        for x in range(0, WINDOW_WIDTH, GRID_SIZE):
            pygame.draw.line(screen, GRAY, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
            pygame.draw.line(screen, GRAY, (0, y), (WINDOW_WIDTH, y))
        
        # 绘制蛇
        for i, (x, y) in enumerate(self.snake):
            rect = pygame.Rect(
                x * GRID_SIZE + 1,
                y * GRID_SIZE + 1,
                GRID_SIZE - 2,
                GRID_SIZE - 2
            )
            if i == 0:
                pygame.draw.rect(screen, GREEN, rect)  # 蛇头
            else:
                pygame.draw.rect(screen, DARK_GREEN, rect)  # 蛇身
        
        # 绘制食物
        food_rect = pygame.Rect(
            self.food[0] * GRID_SIZE + 1,
            self.food[1] * GRID_SIZE + 1,
            GRID_SIZE - 2,
            GRID_SIZE - 2
        )
        pygame.draw.rect(screen, RED, food_rect)
        
        # 显示分数
        # 使用支持中文的字体（虽然这里显示的是英文，但保持一致性）
        try:
            font = pygame.font.SysFont('Microsoft YaHei', 36)
        except:
            font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))

