import sys
import math
import random
import pygame
import os
import math
import random
pygame.init()

W, H = 1080, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("森林冰火人 Demo")
clock = pygame.time.Clock()

GRAVITY = 0.8
MOVE_SPEED = 5
JUMP_SPEED = -13


# ---------------- 字体 ----------------
def get_font(size, bold=False):
    # 直接在 Windows 系统字体文件夹里找中文字体
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",   # 微软雅黑
        "C:/Windows/Fonts/simhei.ttf", # 黑体
        "C:/Windows/Fonts/simsun.ttc", # 宋体
        "C:/Windows/Fonts/Deng.ttf",   # 等线
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            try:
                # 如果系统里有这个文件，直接用它
                return pygame.font.Font(path, size)
            except Exception:
                continue
                
    # 如果上面全没找到，退回系统字体尝试
    for name in ("microsoftyahei", "msyh", "simhei", "dengxian"):
        try:
            return pygame.font.SysFont(name, size, bold=bold)
        except Exception:
            continue
            
    # 最后无奈退回默认
    return pygame.font.Font(None, size)


font_small = get_font(22)
font_mid = get_font(30)
font_big = get_font(50, bold=True)
font_huge = get_font(66, bold=True)


# ---------------- 关卡数据配置 ----------------
# 宝石类保持不变，如果你已经加了不用动它
class Gem:
    def __init__(self, x, y, kind):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.kind = kind
        self.collected = False
        self.anim_t = random.random() * 6.28
    def draw(self, surface):
        if self.collected: return
        offset_y = math.sin(self.anim_t) * 3
        draw_rect = self.rect.copy()
        draw_rect.y += int(offset_y)
        color = (255, 60, 60) if self.kind == "fire" else (60, 150, 255)
        cx, cy = draw_rect.center
        points = [(cx, cy - 12), (cx + 10, cy), (cx, cy + 12), (cx - 10, cy)]
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, (255, 255, 255), points, 2)

# 定义所有关卡的数据
LEVELS = [
    # 第一关（你原来的图）
    {
        "spawn": (80, 512, 140, 512), # (火男x, y, 水女x, y)
        "platforms": [
            pygame.Rect(0, 760, 1080, 40), pygame.Rect(260, 680, 120, 20),
            pygame.Rect(480, 680, 80, 20), pygame.Rect(640, 680, 100, 20),
        ],
        "fire_pool": pygame.Rect(260, 740, 120, 20),
        "poison_pool": pygame.Rect(480, 740, 80, 20),
        "water_pool": pygame.Rect(640, 740, 100, 20),
        "fire_door": pygame.Rect(980, 700, 44, 60),
        "water_door": pygame.Rect(1030, 700, 44, 60),
        "gems": [
            Gem(300, 710, "fire"), Gem(520, 640, "water"),
            Gem(680, 640, "water"), Gem(300, 640, "fire"),
        ]
    },
   # 第二关（立体阶梯攀爬，大帐篷建筑，反向宝石）
{
    # 出生点：(火娃x, y, 水娃x, y) —— 分别在左下角和右下角
    "spawn": (100, 720, 940, 720), 
    
    "platforms": [
        # --- 外围边界 ---
        pygame.Rect(0, 760, 1080, 40),     # 底部地面
        pygame.Rect(0, 0, 1080, 10),       # 顶部天花板
        pygame.Rect(0, 0, 20, 800),        # 左边界
        pygame.Rect(1060, 0, 20, 800),     # 右边界

        # --- 左侧攀爬阶梯（对应图中的砖块） ---
        pygame.Rect(20, 700, 60, 15),      # 左下第一阶
        pygame.Rect(100, 620, 70, 15),     # 第二阶
        pygame.Rect(20, 540, 60, 15),      # 第三阶
        pygame.Rect(100, 460, 70, 15),     # 第四阶
        pygame.Rect(20, 380, 60, 15),      # 第五阶
        pygame.Rect(100, 300, 70, 15),     # 第六阶
        pygame.Rect(20, 220, 60, 15),      # 第七阶
        pygame.Rect(100, 140, 70, 15),     # 第八阶

        # --- 右侧攀爬阶梯（对称结构） ---
        pygame.Rect(1000, 700, 60, 15),    # 右下第一阶
        pygame.Rect(910, 620, 70, 15),     # 第二阶
        pygame.Rect(1000, 540, 60, 15),    # 第三阶
        pygame.Rect(910, 460, 70, 15),     # 第四阶
        pygame.Rect(1000, 380, 60, 15),    # 第五阶
        pygame.Rect(910, 300, 70, 15),     # 第六阶
        pygame.Rect(1000, 220, 60, 15),    # 第七阶
        pygame.Rect(910, 140, 70, 15),     # 第八阶

        # --- 最高处的悬空断裂平台 ---
        pygame.Rect(260, 160, 120, 20),    # 左段
        pygame.Rect(480, 160, 120, 20),    # 中段
        pygame.Rect(700, 160, 120, 20),    # 右段
        # 中间缺口留给玩家跳坑拿宝石

        pygame.Rect(160, 140, 20, 620),    # 中左
        pygame.Rect(900, 140, 20, 620),    # 中右

        # --- 中间两侧突出的过渡平台 ---
        pygame.Rect(180, 260, 160, 20),    # 左边悬空
        pygame.Rect(740, 260, 160, 20),    # 右边悬空
        # --- 左右两侧的箱子 ---
        pygame.Rect(180, 704, 44, 56),     #左箱子
        pygame.Rect(856, 704, 44, 56),     #右箱子

        # --- 中央巨大的“圣诞树”型建筑（遮住了下方的门） ---
        pygame.Rect(530, 620, 20, 140),    # 第0,一座竖条
        pygame.Rect(260, 620, 560, 20),    # 最宽底座
        pygame.Rect(530, 540, 20, 80),     # 第一,二座
        pygame.Rect(320, 540, 440, 20),    # 第二座
        pygame.Rect(530, 460, 20, 80),     # 第二,三座
        pygame.Rect(380, 460, 320, 20),    # 第三层
        pygame.Rect(530, 380, 20, 80),     # 第三,四座
        pygame.Rect(440, 380, 200, 20),    # 第四层
        pygame.Rect(530, 300, 20, 80),     # 第四，五座竖条
        pygame.Rect(500, 300, 80, 20),     # 顶部尖端
    ],
    
    # 天花板悬空平台上的危险池
    "water_pool": pygame.Rect(380, 160, 100, 20),  # 水池在左侧
    "fire_pool": pygame.Rect(600, 160, 100, 20),   # 火池在右侧
    
    # 地面中间（玩家跳下帐篷后，或者从坑里掉下来后的危险区，可不加，这里留空或放中间）
    "poison_pool": pygame.Rect(460, 1040, 40, 20),  # 中间地面小毒池
    
    # 门放在左右下角，被上面的 ^ 型平台罩着
    "fire_door": pygame.Rect(470, 700, 44, 60),    # R门在左侧
    "water_door": pygame.Rect(566, 700, 44, 60),   # B门在右侧
    
    # 宝石分布（根据草图精确放置）
    "gems": [
        # 左右最外侧的爬塔宝石（R在左，B在右）
        Gem(125, 100, "fire"), Gem(933, 100, "water"),
        Gem(120, 580, "fire"), Gem(940, 580, "water"),
        Gem(40, 340, "fire"), Gem(1020, 340, "water"),
        Gem(420, 65, "fire"), Gem(640, 65, "water"),
        Gem(560, 340, "fire"), Gem(500, 340, "water"),
        Gem(500, 500, "fire"), Gem(560, 500, "water"),
        Gem(866, 670,"fire"), Gem(194, 670, "water"),
    ]
}
]

current_level = 0 # 当前关卡索引（0代表第一关，1代表第二关）

# 拾取计数器
global fire_score, water_score
fire_score = 0
water_score = 0
MENU_STARS = [(random.randint(0, W), random.randint(0, H), random.random() * 2 + 1)
              for _ in range(70)]


# ---------------- 玩家 ----------------
class Player:
    def __init__(self, x, y, color, dark, kind):
        self.x = float(x)
        self.y = float(y)
        self.w = 36
        self.h = 48
        self.vx = 0.0
        self.vy = 0.0
        self.color = color
        self.dark = dark
        self.kind = kind
        self.on_ground = False
        self.facing = 1
        self.anim_t = 0.0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, keys, controls):
        left, right, jump = controls

        self.vx = 0
        if keys[left]:
            self.vx = -MOVE_SPEED
            self.facing = -1
        if keys[right]:
            self.vx = MOVE_SPEED
            self.facing = 1

        if keys[jump] and self.on_ground:
            self.vy = JUMP_SPEED
            self.on_ground = False

        # 水平移动 + 碰撞
        self.x += self.vx
        r = self.rect
        for p in platforms:
            if r.colliderect(p):
                if self.vx > 0:
                    self.x = p.left - self.w
                elif self.vx < 0:
                    self.x = p.right
                self.vx = 0
                r = self.rect

        # 屏幕边缘碰撞（左右）
        if self.x < 0:
            self.x = 0
        if self.x + self.w > W:
            self.x = W - self.w

        # 垂直移动 + 碰撞
        self.vy += GRAVITY
        self.y += self.vy
        r = self.rect
        self.on_ground = False
        for p in platforms:
            if r.colliderect(p):
                if self.vy > 0:
                    self.y = p.top - self.h
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    self.y = p.bottom
                    self.vy = 0
                r = self.rect

        # 屏幕边缘碰撞（顶部）
        if self.y < 0:
            self.y = 0
            if self.vy < 0:
                self.vy = 0

        # 走路动画计时
        if self.on_ground and abs(self.vx) > 0.1:
            self.anim_t += 0.3
        else:
            self.anim_t = 0.0

    def draw(self, surface):
        import math
        x, y = int(self.x), int(self.y)
        cx = x + self.w // 2

        # 1. 脚下软阴影
        shadow_surf = pygame.Surface((30, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 100), (0, 0, 30, 10))
        surface.blit(shadow_surf, (cx - 15, y + self.h - 6))

        # 2. 腿部（带描边）
        swing = math.sin(self.anim_t) * 5 if self.on_ground else 0
        leg_y = y + self.h - 14
        
        # 画黑边粗腿
        pygame.draw.line(surface, (20, 20, 20), (cx - 6, leg_y), (int(cx - 6 + swing), y + self.h), 8)
        pygame.draw.line(surface, (20, 20, 20), (cx + 6, leg_y), (int(cx + 6 - swing), y + self.h), 8)
        # 画内部亮色腿
        pygame.draw.line(surface, self.color, (cx - 6, leg_y), (int(cx - 6 + swing), y + self.h), 4)
        pygame.draw.line(surface, self.color, (cx + 6, leg_y), (int(cx + 6 - swing), y + self.h), 4)

        # 3. 身体（带黑描边的胖椭圆）
        body_rect = pygame.Rect(x + 2, y + 12, self.w - 4, self.h - 18)
        pygame.draw.ellipse(surface, (20, 20, 20), body_rect)  # 黑色外描边
        body_inner = body_rect.inflate(-4, -4)
        pygame.draw.ellipse(surface, self.color, body_inner)   # 内部主色

        # 4. 头部（带黑描边的大圆）
        head_center = (cx, y + 12)
        head_radius = 14
        pygame.draw.circle(surface, (20, 20, 20), head_center, head_radius + 2)  # 黑边
        pygame.draw.circle(surface, self.color, head_center, head_radius)        # 主色
        
        # 5. 眼睛（眼白 + 黑瞳孔 + 高光）
        eye_dx = 3 * self.facing
        eye_y = y + 12
        
        # 眼白
        pygame.draw.circle(surface, (255, 255, 255), (cx - 4 + eye_dx, eye_y), 4)
        pygame.draw.circle(surface, (255, 255, 255), (cx + 4 + eye_dx, eye_y), 4)
        # 瞳孔
        pygame.draw.circle(surface, (20, 20, 20), (int(cx - 4 + eye_dx * 1.5), eye_y + 1), 2)
        pygame.draw.circle(surface, (20, 20, 20), (int(cx + 4 + eye_dx * 1.5), eye_y + 1), 2)

        # 6. 头顶标志（带黑描边）
        if self.kind == "fire":
            # 火男：带描边的火焰
            flame_pts = [(cx, y - 12), (cx - 8, y + 2), (cx - 4, y - 2), (cx, y + 2), (cx + 4, y - 2), (cx + 8, y + 2)]
            pygame.draw.polygon(surface, (20, 20, 20), flame_pts) # 外黑边
            inner_flame = [(cx, y - 8), (cx - 4, y + 1), (cx, y + 1), (cx + 4, y + 1)]
            pygame.draw.polygon(surface, (255, 200, 0), inner_flame) # 内黄芯
        else:
            # 水女：带描边的水滴
            drop_pts = [(cx, y - 14), (cx - 7, y), (cx - 7, y + 4), (cx + 7, y + 4), (cx + 7, y)]
            pygame.draw.polygon(surface, (20, 20, 20), drop_pts)   # 外黑边
            pygame.draw.circle(surface, (20, 20, 20), (cx, y + 2), 8)
            
            inner_drop = [(cx, y - 10), (cx - 4, y), (cx - 4, y + 2), (cx + 4, y + 2), (cx + 4, y)]
            pygame.draw.polygon(surface, (150, 220, 255), inner_drop) # 内高光
            pygame.draw.circle(surface, (150, 220, 255), (cx, y + 1), 5)


def overlap_height(a, b):
    """返回两个矩形垂直重叠高度，用于危险池判定（避免起跳瞬间误判）"""
    if not a.colliderect(b):
        return 0
    top = max(a.top, b.top)
    bottom = min(a.bottom, b.bottom)
    return max(0, bottom - top)


# ---------------- 按钮 ----------------
class Button:
    def __init__(self, rect, text, font, bg=(48, 84, 140), hover=(72, 132, 214)):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.bg = bg
        self.hover = hover

    def hit(self, pos):
        return self.rect.collidepoint(pos)

    def draw(self, surface):
        hovering = self.rect.collidepoint(pygame.mouse.get_pos())
        color = self.hover if hovering else self.bg
        pygame.draw.rect(surface, color, self.rect, border_radius=12)
        pygame.draw.rect(surface, (200, 220, 255), self.rect, 2, border_radius=12)
        label = self.font.render(self.text, True, (255, 255, 255))
        surface.blit(label, label.get_rect(center=self.rect.center))


start_btn = Button((440, 340, 200, 60), "开始游戏", font_mid)
quit_btn = Button((440, 420, 200, 60), "退出游戏", font_mid)


def load_level(level_idx):
    global platforms, fire_pool, poison_pool, water_pool
    global fire_door, water_door, gems, fire_score, water_score

    data = LEVELS[level_idx]
    
    # 加载地形
    platforms = data["platforms"]
    fire_pool = data["fire_pool"]
    poison_pool = data["poison_pool"]
    water_pool = data["water_pool"]
    fire_door = data["fire_door"]
    water_door = data["water_door"]

    for pool in (fire_pool, poison_pool, water_pool):
        base_rect = pygame.Rect(pool.x, pool.y+pool.height,pool.width, 1)
        if base_rect not in platforms:
            platforms.append(base_rect)
    # 重置宝石状态
    fire_score = 0
    water_score = 0
    gems = data["gems"]
    for g in gems:
        g.collected = False

def new_players():
    data = LEVELS[current_level]
    fx, fy, wx, wy = data["spawn"]
    return (
        Player(fx, fy, (220, 60, 50), (160, 30, 20), "fire"),
        Player(wx, wy, (60, 130, 220), (30, 80, 160), "water"),
    )

# ---------------- 绘制 ----------------

def draw_menu():
    screen.fill((20, 22, 30))

    # 星星
    for sx, sy, r in MENU_STARS:
        pygame.draw.circle(screen, (90, 95, 120), (sx, sy), int(r))

    # 装饰角色
    pygame.draw.polygon(screen, (255, 140, 40), [(360, 112), (348, 140), (372, 140)])
    pygame.draw.circle(screen, (220, 60, 50), (360, 150), 22)
    pygame.draw.polygon(screen, (120, 200, 255), [(720, 108), (708, 138), (732, 138)])
    pygame.draw.circle(screen, (60, 130, 220), (720, 150), 22)
    title = font_huge.render("森林冰火人", True, (255, 255, 255))
    screen.blit(title, title.get_rect(center=(W // 2, 200)))

    sub = font_small.render("Fireboy & Watergirl   Demo", True, (150, 150, 165))
    screen.blit(sub, sub.get_rect(center=(W // 2, 265)))

    start_btn.draw(screen)
    quit_btn.draw(screen)

    info1 = font_small.render("水娃：A / D 移动    W 跳跃", True, (180, 205, 235))
    info2 = font_small.render("火娃：← / → 移动    ↑ 跳跃", True, (235, 180, 170))
    screen.blit(info1, info1.get_rect(center=(W // 2, 510)))
    screen.blit(info2, info2.get_rect(center=(W // 2, 540)))

def draw_water_pool(surface, rect, ticks):
    """绘制动态水池（蓝色波浪+气泡）"""
    # 1. 底部深水区
    pygame.draw.rect(surface, (20, 80, 180), rect, border_radius=4)
    
    # 2. 动态水面波浪
    wave_points = [(rect.left, rect.bottom), (rect.left, rect.top)]
    for x in range(rect.left, rect.right, 4):
        # 利用正弦波产生起伏，随时间移动
        y = rect.top + math.sin((x + ticks) * 0.007) * 5
        wave_points.append((x, y))
    wave_points.extend([(rect.right, rect.top), (rect.right, rect.bottom)])
    pygame.draw.polygon(surface, (60, 160, 255), wave_points)
    
    # 3. 水面高光
    for x in range(rect.left + 10, rect.right - 10, 40):
        y = rect.top + math.sin((x + ticks) * 0.007) * 5
        pygame.draw.line(surface, (180, 230, 255), (x, y), (x+15, y), 2)

def draw_fire_pool(surface, rect, ticks):
    """绘制动态火池（红色波浪+黄色火苗）"""
    # 1. 底部熔岩
    pygame.draw.rect(surface, (150, 30, 10), rect, border_radius=4)
    
    # 2. 动态火焰尖刺
    fire_points = [(rect.left, rect.bottom), (rect.left, rect.top)]
    for x in range(rect.left, rect.right, 5):
        # 尖锐的波浪，频率更高
        y = rect.top + abs(math.sin((x + ticks) * 0.007)) * -8
        fire_points.append((x, y))
    fire_points.extend([(rect.right, rect.top), (rect.right, rect.bottom)])
    pygame.draw.polygon(surface, (230, 70, 20), fire_points)
    
    # 3. 内层高亮黄火
    inner_rect = rect.inflate(-8, -4)
    fire_inner = [(inner_rect.left, inner_rect.bottom), (inner_rect.left, inner_rect.top)]
    for x in range(inner_rect.left, inner_rect.right, 6):
        y = inner_rect.top + abs(math.sin((x + ticks) * 0.007)) * -5
        fire_inner.append((x, y))
    fire_inner.extend([(inner_rect.right, inner_rect.top), (inner_rect.right, inner_rect.bottom)])
    pygame.draw.polygon(surface, (255, 200, 40), fire_inner)

def draw_poison_pool(surface, rect, ticks):
    """绘制动态毒池（绿色粘液）"""
    # 1. 底部粘液
    pygame.draw.rect(surface, (30, 120, 30), rect, border_radius=4)
    
    # 2. 粘液表面（圆润的波浪）
    poison_points = [(rect.left, rect.bottom), (rect.left, rect.top)]
    for x in range(rect.left, rect.right, 3):
        y = rect.top + math.cos((x - ticks) * 0.007) * 4
        poison_points.append((x, y))
    poison_points.extend([(rect.right, rect.top), (rect.right, rect.bottom)])
    pygame.draw.polygon(surface, (80, 200, 60), poison_points)
    
    # 3. 随机气泡（利用 ticks 实现闪烁效果）
    for i in range(3):
        bx = rect.left + 20 + i * 30
        by = rect.top + 10
        if (ticks // 10 + i) % 3 == 0:
            pygame.draw.circle(surface, (180, 255, 150), (bx, by), 3)

def draw_fancy_door(surface, rect, color, ticks):
    """绘制有呼吸发光效果的拱门"""
    # 1. 门外框（深色）
    pygame.draw.rect(surface, (40, 40, 50), rect, border_radius=12)
    
    # 2. 拱门内部发光（呼吸灯效果）
    glow = abs(math.sin(ticks * 0.003)) * 50
    base_color = (color[0], color[1], color[2])
    glow_color = (
        min(255, int(base_color[0] + glow)),
        min(255, int(base_color[1] + glow)),
        min(255, int(base_color[2] + glow))
    )
    
    inner_rect = rect.inflate(-10, -10)
    pygame.draw.rect(surface, glow_color, inner_rect, border_top_left_radius=10, border_top_right_radius=10)
    
    # 3. 门把手
    pygame.draw.circle(surface, (255, 255, 255), (rect.centerx + 10, rect.centery + 10), 3)

def draw_scene():
    # 背景竖向渐变
    for i in range(H):
        t = i / H
        c = (int(18 + t * 22), int(22 + t * 26), int(32 + t * 32))
        pygame.draw.line(screen, c, (0, i), (W, i))
 # 平台
    for p in platforms:
        pygame.draw.rect(screen, (86, 88, 100), p)
        pygame.draw.rect(screen, (122, 126, 142), p, 2)

    # 获取当前时间（毫秒），用于驱动动画
    ticks = pygame.time.get_ticks()

    # --- 绘制水池、火池、毒池 ---
    draw_water_pool(screen, water_pool, ticks)
    draw_fire_pool(screen, fire_pool, ticks)
    draw_poison_pool(screen, poison_pool, ticks)

    # --- 绘制门 ---
    # 注意：如果是第二关等多门，确保传入对应 Rect 和颜色
    draw_fancy_door(screen, fire_door, (220, 40, 40), ticks)
    draw_fancy_door(screen, water_door, (40, 100, 220), ticks)

    # 宝石
    for g in gems:
        g.draw(screen)
    # 玩家
    fireboy.draw(screen)
    watergirl.draw(screen)

    # HUD
    screen.blit(font_small.render("水娃: A/D 移动, W 跳跃", True, (210, 225, 255)), (20, 20))
    screen.blit(font_small.render("火娃: ←/→ 移动, ↑ 跳跃", True, (255, 220, 220)), (20, 50))
    screen.blit(font_small.render("Esc 返回菜单", True, (150, 150, 165)), (20, 80))
    score_text = font_small.render(f"宝石: 火娃 {fire_score} / 水娃 {water_score}", True, (255, 255, 255))
    screen.blit(score_text, (W - 260, 20))
    length_text = font_small.render(f"关卡： {current_level + 1}/{len(LEVELS)}", True, (255, 255, 255))
    screen.blit(length_text, (W - 260, 50))
    # 新增：读条 UI
    if door_timer > 0:
        # 进度条背景
        bar_rect = pygame.Rect(W // 2 - 100, H // 2 - 20, 200, 40)
        pygame.draw.rect(screen, (40, 40, 50), bar_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), bar_rect, 2, border_radius=10)
        
        # 进度条填充
        progress_w = int(200 * (door_timer / 60))
        fill_rect = pygame.Rect(W // 2 - 100, H // 2 - 20, progress_w, 40)
        pygame.draw.rect(screen, (100, 255, 120), fill_rect, border_radius=10)
        
        # 进度条文字
        text = font_small.render("正在进入...", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(W // 2, H // 2 - 50)))

def draw_overlay(title, color, hint):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))
    t = font_big.render(title, True, color)
    screen.blit(t, t.get_rect(center=(W // 2, 250)))
    h = font_small.render(hint, True, (235, 235, 235))
    screen.blit(h, h.get_rect(center=(W // 2, 320)))

# ---------------- 主循环 ----------------
state = "menu"    # menu / playing / dead / win
load_level(current_level)  #加载当前关卡数据
fireboy, watergirl = new_players()
door_timer = 0

running = True
while running:
    clock.tick(60)
    events = pygame.event.get()

    for event in events:
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and state != "menu":
                state = "menu"
            elif state == "menu" and event.key in (pygame.K_RETURN, pygame.K_SPACE,
                                                   pygame.K_KP_ENTER):
                fireboy, watergirl = new_players()
                state = "playing"
            elif state in ("dead", "win") and event.key == pygame.K_r:
                fireboy, watergirl = new_players()
                door_timer = 0
                load_level(current_level)
                state = "playing"

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if state == "menu":
                if start_btn.hit(event.pos):
                    fireboy, watergirl = new_players()
                    state = "playing"
                elif quit_btn.hit(event.pos):
                    running = False

    if state == "playing":
        keys = pygame.key.get_pressed()
        watergirl.update(keys, (pygame.K_a, pygame.K_d, pygame.K_w))
        fireboy.update(keys, (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP))

        fr, wr = fireboy.rect, watergirl.rect
        for g in gems:
            if not g.collected:
                g.anim_t += 0.1  # 宝石浮动动画计时
                # 水娃吃红宝石
                if g.kind == "fire" and fr.colliderect(g.rect):
                    g.collected = True
                    fire_score += 1
                # 火娃吃蓝宝石
                elif g.kind == "water" and wr.colliderect(g.rect):
                    g.collected = True
                    water_score += 1
# ----------------------------

        dead = (overlap_height(fr, water_pool) > 10 or
                overlap_height(fr, poison_pool) > 10 or
                overlap_height(wr, fire_pool) > 10 or
                overlap_height(wr, poison_pool) > 10)

        if dead:
            state = "dead"
            door_timer = 0
        else:
            if(fr.colliderect(fire_door) and wr.colliderect(water_door)):
                door_timer += 1 
                if door_timer >= 60:
                    if current_level == 0:
                        current_level = 1
                        load_level(current_level)
                        fireboy, watergirl = new_players()
                        door_timer = 0
                    else:
                        state = "win"
            else:
                door_timer = 0

    if state == "menu":
        draw_menu()
    else:
        draw_scene()
        if state == "dead":
            draw_overlay("失败！", (255, 200, 60), "按 R 重开    Esc 返回菜单")
        elif state == "win":
            draw_overlay("通关！", (100, 255, 120), "按 R 重开    Esc 返回菜单")

    pygame.display.flip()

pygame.quit()
sys.exit()