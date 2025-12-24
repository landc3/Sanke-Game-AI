"""
Q-Learning 强化学习算法实现
"""
import random
import pickle
import os
from typing import Dict, Tuple, List
from game import Direction, SnakeGame
from .base_ai import BaseAI


class QLearningAI(BaseAI):
    """使用Q-Learning算法的AI"""
    
    def __init__(self, game: SnakeGame, learning_rate: float = 0.1, 
                 discount_factor: float = 0.9, epsilon: float = 0.1):
        super().__init__(game)
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.q_table: Dict[Tuple, Dict[Direction, float]] = {}
        self.last_state = None
        self.last_action = None
        
    def _get_state_key(self, state: dict) -> Tuple:
        """将状态转换为Q表的键"""
        snake = state['snake']
        food = state['food']
        head = snake[0]
        
        # 简化的状态表示：相对位置
        # (食物相对方向, 前方是否有障碍, 左方是否有障碍, 右方是否有障碍)
        dx = food[0] - head[0]
        dy = food[1] - head[1]
        
        # 食物方向（简化）
        food_dir = (
            1 if dx > 0 else (-1 if dx < 0 else 0),
            1 if dy > 0 else (-1 if dy < 0 else 0)
        )
        
        # 检查危险（前方、左方、右方）
        current_dir = state['direction']
        head_x, head_y = head
        
        # 前方
        front_dx, front_dy = current_dir.value
        front_pos = (head_x + front_dx, head_y + front_dy)
        danger_front = 1 if self._is_dangerous(front_pos, snake) else 0
        
        # 左方（相对于当前方向）
        left_dir = self._get_left_direction(current_dir)
        left_dx, left_dy = left_dir.value
        left_pos = (head_x + left_dx, head_y + left_dy)
        danger_left = 1 if self._is_dangerous(left_pos, snake) else 0
        
        # 右方
        right_dir = self._get_right_direction(current_dir)
        right_dx, right_dy = right_dir.value
        right_pos = (head_x + right_dx, head_y + right_dy)
        danger_right = 1 if self._is_dangerous(right_pos, snake) else 0
        
        return (food_dir, danger_front, danger_left, danger_right)
    
    def _is_dangerous(self, pos: Tuple[int, int], snake: List[Tuple[int, int]]) -> bool:
        """检查位置是否危险（会碰撞）"""
        x, y = pos
        if x < 0 or x >= self.game.grid_width or y < 0 or y >= self.game.grid_height:
            return True
        if pos in snake[:-1]:  # 不包括蛇尾
            return True
        return False
    
    def _get_left_direction(self, direction: Direction) -> Direction:
        """获取当前方向的左侧方向"""
        left_map = {
            Direction.UP: Direction.LEFT,
            Direction.LEFT: Direction.DOWN,
            Direction.DOWN: Direction.RIGHT,
            Direction.RIGHT: Direction.UP
        }
        return left_map[direction]
    
    def _get_right_direction(self, direction: Direction) -> Direction:
        """获取当前方向的右侧方向"""
        right_map = {
            Direction.UP: Direction.RIGHT,
            Direction.RIGHT: Direction.DOWN,
            Direction.DOWN: Direction.LEFT,
            Direction.LEFT: Direction.UP
        }
        return right_map[direction]
    
    def get_action(self, state: dict) -> Direction:
        """使用ε-贪婪策略选择动作"""
        state_key = self._get_state_key(state)
        
        # 初始化Q值
        if state_key not in self.q_table:
            self.q_table[state_key] = {
                Direction.UP: 0.0,
                Direction.DOWN: 0.0,
                Direction.LEFT: 0.0,
                Direction.RIGHT: 0.0
            }
        
        # ε-贪婪策略
        if random.random() < self.epsilon:
            # 探索：随机选择可用动作
            available_actions = self.game.get_available_actions()
            if available_actions:
                action = random.choice(available_actions)
            else:
                action = Direction.RIGHT
        else:
            # 利用：选择Q值最高的动作
            q_values = self.q_table[state_key]
            # 只考虑可用动作
            available_actions = self.game.get_available_actions()
            if available_actions:
                best_action = max(available_actions, key=lambda a: q_values.get(a, 0))
                action = best_action
            else:
                action = Direction.RIGHT
        
        self.last_state = state_key
        self.last_action = action
        return action
    
    def update(self, state: dict, action: Direction, reward: int, 
               next_state: dict, done: bool):
        """更新Q值"""
        if self.last_state is None or self.last_action is None:
            return
        
        state_key = self._get_state_key(next_state)
        
        # 初始化下一个状态的Q值
        if state_key not in self.q_table:
            self.q_table[state_key] = {
                Direction.UP: 0.0,
                Direction.DOWN: 0.0,
                Direction.LEFT: 0.0,
                Direction.RIGHT: 0.0
            }
        
        # Q-Learning更新公式
        current_q = self.q_table[self.last_state][self.last_action]
        
        if done:
            next_max_q = 0
        else:
            next_max_q = max(self.q_table[state_key].values())
        
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * next_max_q - current_q
        )
        
        self.q_table[self.last_state][self.last_action] = new_q
    
    def save_model(self, filepath: str = 'qlearning_model.pkl'):
        """保存Q表"""
        with open(filepath, 'wb') as f:
            pickle.dump(self.q_table, f)
        print(f"模型已保存到 {filepath}")
    
    def load_model(self, filepath: str = 'qlearning_model.pkl'):
        """加载Q表"""
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                self.q_table = pickle.load(f)
            print(f"模型已从 {filepath} 加载")
        else:
            print(f"模型文件 {filepath} 不存在，使用新的Q表")

