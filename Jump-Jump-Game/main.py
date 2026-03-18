from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import math

app = Ursina()

# Окно
window.title = 'Jump-Jump game'
window.borderless = False
window.fullscreen = False
window.exit_button.visible = False
development_mode = True

# Контроллер
player = FirstPersonController()
player.speed = 6          # Скорость игрока
player.jump_height = 2    # Высота прыжка игрока
player.gravity = 1        # Физика падения

game_started = False

platforms = []
obstacles = []
pits = []
finish_platform = None

coord = Text(text = '', position = (-0.85, 0.45), scale = 1.5, background = True)

pause_handler = Entity(parent = camera.ui, enabled = False)

background = Entity(
    parent = pause_handler,
    model = 'quad',
    scale = (2, 1),
    color = color.black66,
    position = (0, 0, 0.1)
)

title = Text(parent = pause_handler, text = 'PAUSE', origin = (0,0), scale = 3, position = (0, 0.2))

# функция продолжения игры
def resume():
    pause_handler.enabled = False,
    mouse.locked = True,
    player.enabled = True
# Функция выхода из игры
def quit_game():
    application.quit()

resume_button = Button(
    parent = pause_handler,
    text = 'Продолжить',
    color = color.azure,
    scale = (0.3, 0.1),
    position = (0, -0.05),
    on_click = resume
)

quit_button = Button(
    parent = pause_handler,
    text = 'Выход',
    color = color.red,
    scale = (0.3, 0.1),
    position = (0, -0.15),
    on_click = quit_game
)

def reset_player():
    player.position = (0, 2, 0)

# Создание платформ
def create_platforms():
    global finish_platform
    start_platform = Entity(        # Стартовая платформа
        model='cube',
        texture = 'texture.png',
        scale=(5, 1, 5),
        position=(0, 0, 0),
        collider='box'
)
    platforms.append(start_platform)
    # Платформы
    platform_positions = [
        (5, 0, 0),    
        (10, 0, 0),   
        (15, 0, 0),  
        (12, 0, 5),    
        (8, 0, 8),     
        (4, 0, 12),     
        (0, 0, 15),     
        (-4, 0, 12),    
        (-8, 0, 8),     
        (-12, 0, 5),    
        (-15, 0, 0),    
        (-12, 0, -5),   
        (-8, 0, -8),    
        (-4, 0, -12),   
        (0, 0, -15),    
    ]
    
    for i, pos in enumerate(platform_positions):
        platform = Entity(
            model='cube',
            color=color.red if i % 2 == 0 else color.blue,
            scale=(3, 0.5, 3),
            position=pos,
            collider='box'
        )
        platforms.append(platform)
    
    finish_platform = Entity(           # Финишная платформа
        model='cube',
        texture = 'finish.png',
        scale=(5, 1, 5),
        position=(0, 0, -20), 
        collider='box'
    )
    platforms.append(finish_platform)

Text(text = 'FINISH', parent = finish_platform, y = 1.5, scale = 5, origin = (0,0), color = color.black)

win_ui = Entity(parent = camera.ui, enabled = False)

win_text = Text(parent = win_ui, text = 'WIN', origin = (0,0), scale = 4, color = color.gold)

# Функция победы
def win_game():
    win_ui.enabled = True
    mouse.locked = False
    player.enabled = False

# Создание препятствий 
def create_obstacles():
    obs_list = [
        Entity(
            model='cube',
            texture = 'brevno2.png',
            scale=(1, 2, 1),
            position=(7.5, 1, 0),
            collider='box'
        ),
        Entity(
            model='cube',
            texture = 'brevno2.png',
            scale=(1, 2, 1),
            position=(13.5, 1, 2.5),
            collider='box'
        ),
        Entity(
            model='cube',
            texture = 'rock.png',
            scale=(2, 1, 2),
            position=(2, 1, 10),
            collider='box'
        ),
        Entity(
            model='cube',
            texture = 'brevno.png',
            scale=(6, 1, 1),
            position=(-10, 1, 4),
            collider='box'
        ),
    ]
    return obs_list

def create_pits():
    pit_list = []
    pit_positions = [
        (2.5, -1, 2.5),    
        (7.5, -1, 2.5),   
        (13.5, -1, 1),    
    ]
    
    for pos in pit_positions:
        pit = Entity(
            model='cube',
            color=color.clear,  
            scale=(2, 0.1, 2),
            position=pos,
            collider='box'
        )
        pits.append(pit)
    
    return pit_list

# Поверхность Земли
def create_environment():
    Entity(
        model='plane',
        texture='white_cube',
        texture_scale=(20, 20),
        scale=100,
        position=(0, -5, 0),
        color = color.dark_gray
    )
    
    Sky() # Небо

create_platforms()
obstacles = create_obstacles()
pits = create_pits()
create_environment

# Игровой цикл
def update():
    # Координаты
    coord.text = f'X:{round(player.x,2)}\nY: {round(player.y, 2)}\nZ: {round(player.z, 2)}'
    
    if not game_started or win_ui.enabled:
        return

    # Функция вращения препятствий
    for i, obstacle in enumerate(obstacles):
        if i < 2:
            obstacle.rotation_y += time.dt * 50   
    
    # Функция перемещения вперед-назад
    if len(obstacles) > 2:
        obstacles[2].z = 10 + math.sin(time.time() * 3) * 4   
    # Функция перемещния влево-вправо
    if len(obstacles) > 3:
        obstacles[3].x = -10 + math.cos(time.time() * 2) * 2  
    
    # Условие поражения
    if player.y < -5:
        reset_player()

    # Условие победы
    dist = distance(player.position, finish_platform.position)

    if dist < 3:   
        win_game()

def input(key):
    global game_started
    
    # Старт
    if key == 'space' and not game_started:
        game_started = True
        print("Игра началась! Доберитесь до финиша!")
        mouse.locked = True
        mouse.visible = False


    # Пауза
    if key == 'escape':
        pause_handler.enabled = not pause_handler.enabled

        if pause_handler.enabled:
            mouse.locked = False
            player.enabled = False
        else:
            mouse.locked = True
            player.enabled = True

    # Включение координат
    if key == 'f3':
        coord.enabled = not coord.enabled

app.run()

