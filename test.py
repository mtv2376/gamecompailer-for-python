from gamecompailer import*

multithreading(4, True)
anisotropic.filter = True
shadow.enable(2)  # Среднее качество теней
void('lightblue')
    
    # Камера от 3-го лица
K = camera()
K.color = "cyan"
K.camera(model=sphere)
K.coordinates(coordinates=[0, 2, 0], right=[0, 0])
K.controller(
    w=forward(100),
    s=forward(-1000),
    a=right(-80),
    d=right(80),
    space=up(60),
    shift=up(-60)
)
K.first_person
    
    # Пол - асфальт
floor = plane(width=60, depth=60)
floor.nature = "asphalt"
floor.coordinates(coordinates=[0, 0, 0], right=[0, 0, 0], scale=[1, 1, 1])
floor.spawn
    
    # Металлическая сфера с физикой
metal_ball = sphere()
metal_ball.nature = "metal"
metal_ball.coordinates(coordinates=[0, 5, -5], right=[0, 0, 0], scale=[1, 1, 1])
metal_ball.physics = True
metal_ball.mass = 2.0
metal_ball.spawn
    
    # Стеклянный стакан
glass_cup = glass.model
glass_cup.nature = "glass"
glass_cup.coordinates(coordinates=[4, 0.5, -3], right=[0, 0, 0], scale=[1.5, 1.5, 1.5])
glass_cup.spawn
    
    # Каменный куб
stone_cube = cube()
stone_cube.nature = "stone"
stone_cube.coordinates(coordinates=[-4, 0.5, -3], right=[0, 30, 0], scale=[1, 1, 1])
stone_cube.spawn
    
    # Деревянный куб
wood_cube = cube()
wood_cube.nature = "planks"
wood_cube.coordinates(coordinates=[-4, 0.5, 3], right=[0, 45, 0], scale=[1.2, 1.2, 1.2])
wood_cube.spawn
    
    # Травяная платформа
grass_platform = cube()
grass_platform.nature = "grass"
grass_platform.coordinates(coordinates=[4, 0.25, 3], right=[0, 0, 0], scale=[3, 0.5, 3])
grass_platform.spawn
    
    # Гравийная дорожка
gravel_path = cube()
gravel_path.nature = "gravel"
gravel_path.coordinates(coordinates=[0, 0.1, 8], right=[0, 0, 0], scale=[4, 0.2, 8])
gravel_path.spawn
    
    # Прыгающий мяч (красный, резиновый)
bouncy_ball = sphere()
bouncy_ball.color = "red"
bouncy_ball.coordinates(coordinates=[6, 8, 0], right=[0, 0, 0], scale=[0.7, 0.7, 0.7])
bouncy_ball.physics = True
bouncy_ball.bounciness = 0.85  # Очень упругий
bouncy_ball.friction = 0.3
bouncy_ball.mass = 0.5
bouncy_ball.spawn
    
    # Вращающееся колесо
spinning_wheel = wheel()
spinning_wheel.nature = "metal"
spinning_wheel.animation(right(4), inf)
spinning_wheel.coordinates(coordinates=[-8, 2, 0], right=[90, 0, 0], scale=[3, 3, 3])
spinning_wheel.spawn
    
    # Пирамида
pyramid = triangle()
pyramid.color = "yellow"
pyramid.coordinates(coordinates=[8, 0.5, -8], right=[0, 0, 0], scale=[2, 2, 2])
pyramid.spawn
    
    # Несколько падающих кубов
for i in range(5):
    falling_cube = cube()
    falling_cube.color = ["red", "green", "blue", "yellow", "magenta"][i]
    falling_cube.coordinates(
        coordinates=[-10 + i * 2, 10 + i * 2, -10],
        right=[i * 15, i * 20, i * 10],
        scale=[0.6, 0.6, 0.6]
    )
    falling_cube.physics = True
    falling_cube.mass = 0.3 + i * 0.2
    falling_cube.bounciness = 0.4
    falling_cube.spawn
    
    # Шахматная доска
chess_floor = cube()
chess_floor.color = chess("white", "black")
chess_floor.coordinates(coordinates=[10, 0.05, 10], right=[0, 0, 0], scale=[8, 0.1, 8])
chess_floor.spawn
    
    # Тор (бублик)
donut = unsphere()
donut.color = "magenta"
donut.animation(right(2), inf)
donut.coordinates(coordinates=[0, 3, -15], right=[45, 0, 0], scale=[2, 2, 2])
donut.spawn

run(1280, 720, "3DCompiler v3.0 - Демонстрация")
