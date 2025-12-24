# AI 贪吃蛇项目

一个使用Python实现的AI贪吃蛇游戏，支持多种AI算法。

## 功能特性

- 🎮 完整的贪吃蛇游戏实现
- 🤖 多种AI算法支持：
  - A* 路径搜索算法
  - Q-Learning 强化学习算法
  - 可扩展的AI接口，方便添加新算法
- 📊 可视化游戏界面
- 📈 性能统计和训练数据可视化

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 运行游戏（手动模式）
```bash
python main.py --mode manual
```

### 运行A* AI
```bash
python main.py --mode astar
```

### 运行Q-Learning AI
```bash
python main.py --mode qlearning
```

### 训练Q-Learning模型
```bash
python main.py --mode train
```

## 项目结构

```
Sanke-Game-AI/
├── game.py          # 游戏核心逻辑
├── ai/
│   ├── __init__.py
│   ├── base_ai.py   # AI基类
│   ├── astar_ai.py  # A*算法实现
│   └── qlearning_ai.py  # Q-Learning实现
├── main.py          # 主程序入口
├── requirements.txt # 依赖包
└── README.md        # 项目说明
```

## AI算法说明

### A* 算法
使用A*路径搜索算法找到从蛇头到食物的最短路径，同时避开障碍物。

### Q-Learning
使用强化学习算法，通过不断训练学习最优策略。

## 开发计划

- [x] 基础游戏实现
- [x] A* AI算法
- [x] Q-Learning算法
- [ ] Deep Q-Network (DQN)
- [ ] 遗传算法
- [ ] 性能对比分析

