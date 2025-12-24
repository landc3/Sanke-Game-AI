"""
A* 路径搜索算法实现
"""
import heapq
from typing import List, Tuple, Optional
from game import Direction, SnakeGame
from .base_ai import BaseAI


class AStarAI(BaseAI):
    """使用A*算法寻找最优路径的AI"""
    
    def __init__(self, game: SnakeGame):
        super().__init__(game)
        self.path: List[Tuple[int, int]] = []
    
    def get_action(self, state: dict) -> Direction:
        """使用A*算法找到路径并返回下一步动作"""
        snake = state['snake']
        food = state['food']
        head = snake[0]
        
        # 如果当前路径为空或路径不可用，重新计算
        if not self.path or head != self.path[0]:
            self.path = self._astar_search(head, food, snake)
        
        # 如果找到路径，返回下一步方向
        if len(self.path) > 1:
            next_pos = self.path[1]
            direction = self._get_direction(head, next_pos)
            # 更新路径
            self.path.pop(0)
            return direction
        
        # 如果找不到路径，使用安全移动
        return self._safe_move(head, snake)
    
    def _astar_search(self, start: Tuple[int, int], goal: Tuple[int, int], 
                     snake: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """A*搜索算法"""
        def heuristic(pos: Tuple[int, int]) -> int:
            """曼哈顿距离启发式函数"""
            return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
        
        def get_neighbors(pos: Tuple[int, int]) -> List[Tuple[int, int]]:
            """获取邻居节点"""
            x, y = pos
            neighbors = [
                (x + 1, y), (x - 1, y),
                (x, y + 1), (x, y - 1)
            ]
            # 过滤掉越界和蛇身的位置
            valid_neighbors = []
            for n in neighbors:
                nx, ny = n
                if (0 <= nx < self.game.grid_width and 
                    0 <= ny < self.game.grid_height and 
                    n not in snake[:-1]):  # 不包括蛇尾（因为会移动）
                    valid_neighbors.append(n)
            return valid_neighbors
        
        # A*算法
        open_set = [(0, start)]
        came_from = {}
        g_score = {start: 0}
        f_score = {start: heuristic(start)}
        closed_set = set()
        
        while open_set:
            current = heapq.heappop(open_set)[1]
            
            if current == goal:
                # 重构路径
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start)
                return list(reversed(path))
            
            closed_set.add(current)
            
            for neighbor in get_neighbors(current):
                if neighbor in closed_set:
                    continue
                
                tentative_g_score = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristic(neighbor)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
        
        # 如果找不到路径，返回空列表
        return []
    
    def _get_direction(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int]) -> Direction:
        """根据两个位置计算方向"""
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]
        
        if dx > 0:
            return Direction.RIGHT
        elif dx < 0:
            return Direction.LEFT
        elif dy > 0:
            return Direction.DOWN
        else:
            return Direction.UP
    
    def _safe_move(self, head: Tuple[int, int], snake: List[Tuple[int, int]]) -> Direction:
        """安全移动：选择不会立即碰撞的方向"""
        x, y = head
        directions = [
            (Direction.RIGHT, (x + 1, y)),
            (Direction.LEFT, (x - 1, y)),
            (Direction.DOWN, (x, y + 1)),
            (Direction.UP, (x, y - 1))
        ]
        
        # 过滤掉会碰撞的方向
        safe_directions = []
        for direction, pos in directions:
            nx, ny = pos
            if (0 <= nx < self.game.grid_width and 
                0 <= ny < self.game.grid_height and 
                pos not in snake[:-1]):
                safe_directions.append(direction)
        
        # 如果有安全方向，选择第一个
        if safe_directions:
            return safe_directions[0]
        
        # 如果没有安全方向，返回当前方向（游戏会结束）
        return Direction.RIGHT

