"""
主程序入口
"""
import pygame
import argparse
import sys
from game import SnakeGame, Direction, WINDOW_WIDTH, WINDOW_HEIGHT
from ai.astar_ai import AStarAI
from ai.qlearning_ai import QLearningAI


def get_chinese_font(size):
    """
    获取支持中文的字体
    
    Args:
        size: 字体大小
        
    Returns:
        pygame.font.Font对象
    """
    # 尝试使用系统中文字体
    chinese_fonts = ['Microsoft YaHei', 'SimHei', 'SimSun', 'KaiTi']
    for font_name in chinese_fonts:
        try:
            font = pygame.font.SysFont(font_name, size)
            # 测试是否能正确渲染中文
            test_surface = font.render('测试', True, (255, 255, 255))
            if test_surface.get_width() > 0:
                return font
        except:
            continue
    
    # 如果系统字体都不可用，尝试使用默认字体
    return pygame.font.Font(None, size)

# 关卡配置：不同关卡对应不同的速度（难度）
LEVELS = {
    1: {"name": "简单", "speed": 5, "color": (0, 255, 0)},      # 绿色
    2: {"name": "中等", "speed": 10, "color": (255, 255, 0)},   # 黄色
    3: {"name": "困难", "speed": 15, "color": (255, 165, 0)},   # 橙色
    4: {"name": "专家", "speed": 20, "color": (255, 0, 0)},     # 红色
    5: {"name": "地狱", "speed": 30, "color": (128, 0, 128)}    # 紫色
}


def show_level_selection(screen) -> int:
    """
    显示关卡选择界面
    
    Returns:
        选择的关卡编号（1-5），如果关闭窗口返回0
    """
    from game import BLACK, WHITE, GRAY
    
    selected_level = 1
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 0
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_level = max(1, selected_level - 1)
                elif event.key == pygame.K_DOWN:
                    selected_level = min(len(LEVELS), selected_level + 1)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return selected_level
                elif event.key == pygame.K_ESCAPE:
                    return 0
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]:
                    # 直接按数字键选择关卡
                    level_num = int(event.unicode)
                    if 1 <= level_num <= len(LEVELS):
                        return level_num
        
        # 绘制界面
        screen.fill(BLACK)
        
        # 标题
        title_font = get_chinese_font(48)
        title_text = title_font.render("选择关卡", True, WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 80))
        screen.blit(title_text, title_rect)
        
        # 绘制关卡选项
        option_font = get_chinese_font(36)
        hint_font = get_chinese_font(24)
        
        start_y = 150
        spacing = 70
        
        for level_num, level_info in LEVELS.items():
            y_pos = start_y + (level_num - 1) * spacing
            
            # 如果是选中的关卡，高亮显示
            if level_num == selected_level:
                # 绘制选中背景
                highlight_rect = pygame.Rect(
                    WINDOW_WIDTH // 2 - 200,
                    y_pos - 25,
                    400,
                    50
                )
                pygame.draw.rect(screen, GRAY, highlight_rect)
                pygame.draw.rect(screen, level_info["color"], highlight_rect, 3)
            
            # 关卡名称和速度
            level_text = f"关卡 {level_num}: {level_info['name']} (速度: {level_info['speed']})"
            text_color = level_info["color"] if level_num == selected_level else WHITE
            text_surface = option_font.render(level_text, True, text_color)
            text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, y_pos))
            screen.blit(text_surface, text_rect)
        
        # 操作提示
        hint_y = start_y + len(LEVELS) * spacing + 40
        hints = [
            "使用 ↑↓ 键选择关卡",
            "按 Enter 或 Space 确认",
            "按 1-5 数字键快速选择",
            "按 ESC 退出"
        ]
        
        for i, hint in enumerate(hints):
            hint_text = hint_font.render(hint, True, WHITE)
            hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, hint_y + i * 25))
            screen.blit(hint_text, hint_rect)
        
        pygame.display.flip()
        pygame.time.Clock().tick(60)
    
    return 0


def main():
    parser = argparse.ArgumentParser(description='AI贪吃蛇游戏')
    parser.add_argument('--mode', type=str, default='manual',
                       choices=['manual', 'astar', 'qlearning', 'train'],
                       help='游戏模式：manual(手动), astar(A*算法), qlearning(Q-Learning), train(训练)')
    parser.add_argument('--speed', type=int, default=10,
                       help='游戏速度（帧率，默认10）')
    parser.add_argument('--model', type=str, default='qlearning_model.pkl',
                       help='Q-Learning模型文件路径')
    
    args = parser.parse_args()
    
    # 初始化Pygame
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('AI贪吃蛇游戏')
    clock = pygame.time.Clock()
    
    # 如果不是训练模式，显示关卡选择界面
    selected_level = 0
    game_speed = args.speed
    
    if args.mode != 'train':
        selected_level = show_level_selection(screen)
        if selected_level == 0:
            # 用户关闭了窗口或按了ESC
            pygame.quit()
            sys.exit()
        
        # 根据选择的关卡设置速度
        game_speed = LEVELS[selected_level]["speed"]
        print(f"已选择关卡: {LEVELS[selected_level]['name']} (速度: {game_speed})")
    
    # 创建游戏实例
    game = SnakeGame()
    ai = None
    
    # 根据模式初始化AI
    if args.mode == 'astar':
        ai = AStarAI(game)
    elif args.mode == 'qlearning':
        ai = QLearningAI(game, epsilon=0.0)  # 测试模式，不探索
        ai.load_model(args.model)
    elif args.mode == 'train':
        ai = QLearningAI(game, epsilon=0.3)  # 训练模式，更多探索
        ai.load_model(args.model)
        print("开始训练Q-Learning模型...")
        print("按ESC退出训练")
    
    running = True
    paused = False
    
    # 训练模式
    if args.mode == 'train':
        episode = 0
        total_score = 0
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
            
            if not paused:
                # 获取AI动作
                state = game.get_state()
                action = ai.get_action(state)
                
                # 执行动作
                next_state, reward, done = game.step(action)
                
                # 更新AI
                ai.update(state, action, reward, next_state, done)
                
                # 如果游戏结束，重置
                if done:
                    episode += 1
                    total_score += game.score
                    if episode % 100 == 0:
                        avg_score = total_score / 100
                        print(f"Episode {episode}, 平均分数: {avg_score:.2f}")
                        total_score = 0
                        # 定期保存模型
                        ai.save_model(args.model)
                    
                    game.reset()
                    if isinstance(ai, AStarAI):
                        ai.path = []
            
            # 渲染（训练时可以降低渲染频率）
            if episode % 10 == 0:  # 每10局渲染一次
                game.render(screen)
                pygame.display.flip()
            
            clock.tick(args.speed * 10)  # 训练时加快速度
        
        # 保存最终模型
        if isinstance(ai, QLearningAI):
            ai.save_model(args.model)
    
    # 游戏模式
    else:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        paused = not paused
                    elif args.mode == 'manual':
                        # 手动模式：键盘控制
                        if event.key == pygame.K_UP:
                            game.next_direction = Direction.UP
                        elif event.key == pygame.K_DOWN:
                            game.next_direction = Direction.DOWN
                        elif event.key == pygame.K_LEFT:
                            game.next_direction = Direction.LEFT
                        elif event.key == pygame.K_RIGHT:
                            game.next_direction = Direction.RIGHT
                    elif event.key == pygame.K_r:
                        # 重置游戏
                        game.reset()
                        if isinstance(ai, AStarAI):
                            ai.path = []
            
            if not paused:
                if args.mode != 'manual' and ai:
                    # AI模式：使用AI决策
                    state = game.get_state()
                    action = ai.get_action(state)
                    next_state, reward, done = game.step(action)
                    
                    if isinstance(ai, QLearningAI):
                        ai.update(state, action, reward, next_state, done)
                    
                    if done:
                        print(f"游戏结束！分数: {game.score}")
                        # 可以选择自动重置或等待用户按R
                        # game.reset()
                        # if isinstance(ai, AStarAI):
                        #     ai.path = []
                elif args.mode == 'manual':
                    # 手动模式：使用当前方向
                    game.step()
                    if game.game_over:
                        print(f"游戏结束！分数: {game.score}")
            
            # 渲染
            game.render(screen)
            
            # 显示当前关卡信息
            if selected_level > 0:
                from game import WHITE
                font = get_chinese_font(24)
                level_info = LEVELS[selected_level]
                level_text = font.render(
                    f"关卡: {level_info['name']} | 速度: {game_speed}",
                    True, WHITE
                )
                screen.blit(level_text, (WINDOW_WIDTH - 250, 10))
            
            pygame.display.flip()
            clock.tick(game_speed)
    
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()

