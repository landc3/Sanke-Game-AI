"""
AI基类
"""
from abc import ABC, abstractmethod
from game import Direction


class BaseAI(ABC):
    """AI基类，所有AI算法都应继承此类"""
    
    def __init__(self, game):
        self.game = game
    
    @abstractmethod
    def get_action(self, state: dict) -> Direction:
        """
        根据当前状态获取动作
        
        Args:
            state: 游戏状态字典
            
        Returns:
            Direction: 选择的动作方向
        """
        pass
    
    def update(self, state: dict, action: Direction, reward: int, next_state: dict, done: bool):
        """
        更新AI（用于学习型算法）
        
        Args:
            state: 当前状态
            action: 执行的动作
            reward: 获得的奖励
            next_state: 下一个状态
            done: 是否结束
        """
        pass

