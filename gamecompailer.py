"""
3DCompiler - Python библиотека для 3D реализации
Версия: 3.0.0
Улучшения: физика, графика, материалы, скайбокс, многопоточность
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math
import threading
import multiprocessing
import time
import os
import sys
import py_compile
import compileall
import importlib.util
import random
from typing import List, Tuple, Dict, Optional, Union
from concurrent.futures import ThreadPoolExecutor, as_completed
from enum import Enum
import warnings
import struct
import marshal
import traceback

warnings.filterwarnings('ignore')

# Pydub для звука
try:
    from pydub import AudioSegment
    from pydub.playback import play
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False


# ==================== СПРАВКА ====================

HELP_TEXT = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                           3DCompiler v3.0 - СПРАВКА                          ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  НАСТРОЙКИ:                                                                  ║
║    multithreading(cores, True/False) - многопоточность                       ║
║    anisotropic.filter = True/False   - анизотропная фильтрация              ║
║    shadow.enable() / shadow.disable() - тени                                 ║
║    void('color')                      - цвет скайбокса                       ║
║                                                                              ║
║  ЦВЕТА:                                                                      ║
║    blue, green, lightblue, cyan, bold, red, yellow, magenta, white, black   ║
║    chess('color1', 'color2') - шахматный паттерн                            ║
║                                                                              ║
║  МОДЕЛИ:                                                                     ║
║    cube()      - куб                  sphere()    - сфера                   ║
║    rectangle() - прямоугольник        triangle()  - треугольник             ║
║    unsphere()  - тор                  wheel()     - колесо                  ║
║    plane()     - плоскость            glass.model - стакан                  ║
║    model.load('path.obj') - загрузка OBJ модели                             ║
║                                                                              ║
║  МАТЕРИАЛЫ (nature):                                                         ║
║    glass   - стекло (прозрачность, блики)                                   ║
║    grass   - трава (зелёный цвет, шероховатость)                            ║
║    stone   - камень (серый, матовый)                                        ║
║    planks  - дерево (коричневый, текстура)                                  ║
║    metal   - металл (блики, отражения)                                      ║
║    asphalt - асфальт (тёмный, шероховатый)                                  ║
║    gravel  - гравий (серо-коричневый, очень шероховатый)                    ║
║    sound   - звуковой объект                                                 ║
║                                                                              ║
║  СВОЙСТВА ОБЪЕКТА:                                                           ║
║    obj.color = "red"                  - цвет                                 ║
║    obj.nature = "metal"               - материал                             ║
║    obj.coordinates(coordinates=[x,y,z], right=[rx,ry,rz], scale=[sx,sy,sz]) ║
║    obj.controller(w=forward(50), ...) - управление                          ║
║    obj.animation(action, loops)       - анимация                             ║
║    obj.collision = True               - коллизия                             ║
║    obj.physics = True                 - физика                               ║
║    obj.mass = 1.0                     - масса                                ║
║    obj.friction = 0.5                 - трение                               ║
║    obj.bounciness = 0.3               - упругость                            ║
║    obj.spawn                          - создать объект                       ║
║                                                                              ║
║  КАМЕРА:                                                                     ║
║    cam = camera()                                                            ║
║    cam.coordinates(coordinates=[x,y,z], right=[pitch, yaw])                 ║
║    cam.controller(w=forward(50), ...)                                       ║
║    cam.camera(model=sphere)           - модель для 3-го лица                ║
║    cam.first_person                   - режим от 1-го лица                  ║
║    cam.third_person                   - режим от 3-го лица                  ║
║                                                                              ║
║  ДЕЙСТВИЯ:                                                                   ║
║    forward(distance)  - движение вперёд/назад                               ║
║    right(angle)       - поворот                                              ║
║    up(distance)       - движение вверх/вниз                                 ║
║    strafe(distance)   - движение влево/вправо                               ║
║                                                                              ║
║  ФИЗИКА:                                                                     ║
║    - Гравитация                                                              ║
║    - Столкновения с землёй                                                   ║
║    - Трение (зависит от материала)                                          ║
║    - Упругость при отскоке                                                   ║
║    - Масса влияет на инерцию                                                ║
║                                                                              ║
║  УПРАВЛЕНИЕ В ИГРЕ:                                                          ║
║    WASD        - движение                                                    ║
║    SPACE/SHIFT - вверх/вниз                                                  ║
║    ПКМ + мышь  - вращение камеры                                            ║
║    ESC         - выход                                                       ║
║    F1          - показать FPS                                                ║
║    F2          - wireframe режим                                             ║
║                                                                              ║
║  ЗАПУСК:                                                                     ║
║    run(width, height, "Title")                                               ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

def show_help():
    """Показать справку"""
    print(HELP_TEXT)


# ==================== КОМПИЛЯЦИЯ ====================

def create_pycache():
    """Создание __pycache__ и .pyc файлов"""
    if '__file__' in globals():
        current_file = os.path.abspath(__file__)
        current_dir = os.path.dirname(current_file)
    else:
        current_dir = os.getcwd()
        current_file = None
    
    pycache_dir = os.path.join(current_dir, '__pycache__')
    
    try:
        if not os.path.exists(pycache_dir):
            os.makedirs(pycache_dir)
            print(f"[OK] Создана папка: {pycache_dir}")
    except Exception as e:
        print(f"[ОШИБКА] {e}")
        return None
    
    if current_file and os.path.exists(current_file):
        try:
            py_version = f"cpython-{sys.version_info.major}{sys.version_info.minor}"
            base_name = os.path.splitext(os.path.basename(current_file))[0]
            pyc_path = os.path.join(pycache_dir, f"{base_name}.{py_version}.pyc")
            py_compile.compile(current_file, cfile=pyc_path, doraise=True)
            print(f"[OK] Скомпилирован: {os.path.basename(pyc_path)}")
        except Exception as e:
            print(f"[WARN] Компиляция: {e}")
    
    return pycache_dir


# ==================== КОНФИГУРАЦИЯ ====================

class Config:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance
    
    def _init(self):
        self.multithreading_enabled = False
        self.thread_count = 1
        self.anisotropic_filter = False
        self.anisotropic_level = 1.0
        self.shadows_enabled = False
        self.thread_pool = None
        self.physics_substeps = 4
        self.gravity = -15.0
        self.show_fps = False
        self.wireframe = False

_config = Config()


# ==================== МНОГОПОТОЧНОСТЬ (ИСПРАВЛЕНО) ====================

class ThreadManager:
    """Менеджер многопоточности"""
    
    def __init__(self):
        self._pool = None
        self._enabled = False
        self._cores = 1
        self._tasks_completed = 0
        self._lock = threading.Lock()
    
    def enable(self, cores: int):
        """Включить многопоточность"""
        if cores <= 0:
            cores = multiprocessing.cpu_count()
        
        self._cores = min(cores, multiprocessing.cpu_count())
        
        # Закрываем старый пул
        if self._pool:
            self._pool.shutdown(wait=False)
        
        # Создаём новый пул
        self._pool = ThreadPoolExecutor(
            max_workers=self._cores,
            thread_name_prefix="3DCompiler"
        )
        self._enabled = True
        _config.multithreading_enabled = True
        _config.thread_count = self._cores
        _config.thread_pool = self._pool
        
        print(f"[OK] Многопоточность: {self._cores} потоков (из {multiprocessing.cpu_count()} доступных)")
        return True
    
    def disable(self):
        """Выключить многопоточность"""
        if self._pool:
            self._pool.shutdown(wait=True)
            self._pool = None
        self._enabled = False
        _config.multithreading_enabled = False
        _config.thread_pool = None
        print("[OK] Многопоточность выключена")
    
    def submit_tasks(self, func, items):
        """Выполнить задачи параллельно"""
        if not self._enabled or not self._pool:
            # Выполняем последовательно
            for item in items:
                func(item)
            return
        
        try:
            futures = [self._pool.submit(func, item) for item in items]
            for future in as_completed(futures, timeout=0.1):
                try:
                    future.result()
                    with self._lock:
                        self._tasks_completed += 1
                except Exception:
                    pass
        except Exception:
            # Fallback на последовательное выполнение
            for item in items:
                try:
                    func(item)
                except:
                    pass
    
    @property
    def stats(self):
        return f"Потоки: {self._cores}, Задач выполнено: {self._tasks_completed}"

_thread_manager = ThreadManager()


def multithreading(cores: int = None, enabled: bool = True):
    """Настройка многопоточности"""
    if enabled and cores:
        _thread_manager.enable(cores)
    else:
        _thread_manager.disable()


# ==================== ШЕЙДЕРЫ (ИСПРАВЛЕНО) ====================

class AnisotropicFilter:
    """Анизотропная фильтрация"""
    
    def __init__(self):
        self._enabled = False
        self._max_level = 1.0
        self._current_level = 1.0
    
    @property
    def filter(self):
        return self._enabled
    
    @filter.setter
    def filter(self, value: bool):
        self._enabled = bool(value)
        _config.anisotropic_filter = self._enabled
        
        if self._enabled:
            # Проверяем поддержку
            try:
                # Получаем максимальный уровень анизотропии
                self._max_level = glGetFloatv(GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT)
                self._current_level = min(16.0, self._max_level)
                _config.anisotropic_level = self._current_level
                print(f"[OK] Анизотропная фильтрация: {self._current_level}x (макс: {self._max_level}x)")
            except Exception:
                # Если расширение недоступно
                self._max_level = 1.0
                self._current_level = 1.0
                print("[OK] Анизотропная фильтрация включена (применится при запуске)")
        else:
            print("[OK] Анизотропная фильтрация выключена")
    
    def apply_to_texture(self, texture_id):
        """Применить к текстуре"""
        if self._enabled and self._current_level > 1.0:
            try:
                glBindTexture(GL_TEXTURE_2D, texture_id)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAX_ANISOTROPY_EXT, self._current_level)
            except:
                pass

anisotropic = AnisotropicFilter()


class ShadowManager:
    """Менеджер теней"""
    
    def __init__(self):
        self._enabled = False
        self._quality = 2  # 1-low, 2-medium, 3-high
    
    def enable(self, quality: int = 2):
        self._enabled = True
        self._quality = max(1, min(3, quality))
        _config.shadows_enabled = True
        print(f"[OK] Тени включены (качество: {['низкое', 'среднее', 'высокое'][self._quality-1]})")
        return self
    
    def disable(self):
        self._enabled = False
        _config.shadows_enabled = False
        print("[OK] Тени выключены")
        return self
    
    @property
    def enabled(self):
        return self._enabled

shadow = ShadowManager()


# ==================== ЦВЕТА ====================

class Colors:
    BLUE = (0.2, 0.4, 0.9, 1.0)
    GREEN = (0.2, 0.7, 0.2, 1.0)
    LIGHTBLUE = (0.53, 0.81, 0.92, 1.0)
    CYAN = (0.0, 0.8, 0.8, 1.0)
    BOLD = (0.4, 0.4, 0.4, 1.0)
    RED = (0.9, 0.2, 0.2, 1.0)
    YELLOW = (0.9, 0.9, 0.2, 1.0)
    MAGENTA = (0.9, 0.2, 0.9, 1.0)
    WHITE = (1.0, 1.0, 1.0, 1.0)
    BLACK = (0.05, 0.05, 0.05, 1.0)
    ASPHALT = (0.15, 0.15, 0.18, 1.0)
    GRAVEL = (0.45, 0.42, 0.38, 1.0)
    STONE = (0.5, 0.5, 0.52, 1.0)
    WOOD = (0.55, 0.35, 0.18, 1.0)
    GRASS_COLOR = (0.25, 0.6, 0.2, 1.0)
    
    _map = {
        'blue': BLUE, 'green': GREEN, 'lightblue': LIGHTBLUE,
        'cyan': CYAN, 'bold': BOLD, 'red': RED, 'yellow': YELLOW,
        'magenta': MAGENTA, 'white': WHITE, 'black': BLACK,
        'asphalt': ASPHALT, 'gravel': GRAVEL, 'stone': STONE,
        'wood': WOOD, 'grass': GRASS_COLOR
    }
    
    @classmethod
    def get(cls, name):
        if isinstance(name, (list, tuple)):
            if len(name) >= 4:
                return tuple(float(x) for x in name[:4])
            elif len(name) >= 3:
                return (float(name[0]), float(name[1]), float(name[2]), 1.0)
        if isinstance(name, str):
            return cls._map.get(name.lower(), cls.WHITE)
        return cls.WHITE


class ChessColor:
    def __init__(self, color1, color2):
        self.color1 = Colors.get(color1)
        self.color2 = Colors.get(color2)
    
    def get_color(self, x, y, z=0):
        return self.color1 if (int(x*2) + int(y*2) + int(z*2)) % 2 == 0 else self.color2

def chess(color1, color2):
    return ChessColor(color1, color2)


# ==================== МАТЕРИАЛЫ (ИСПРАВЛЕНО) ====================

class Nature(Enum):
    NONE = "none"
    GLASS = "glass"
    GRASS = "grass"
    STONE = "stone"
    PLANKS = "planks"
    METAL = "metal"
    SOUND = "sound"
    ASPHALT = "asphalt"
    GRAVEL = "gravel"


class MaterialProperties:
    """Свойства материалов с визуальными и физическими параметрами"""
    
    PROPS = {
        Nature.NONE: {
            'shininess': 30.0,
            'transparency': 1.0,
            'specular': (0.3, 0.3, 0.3, 1.0),
            'ambient': (0.2, 0.2, 0.2, 1.0),
            'emission': (0.0, 0.0, 0.0, 1.0),
            'friction': 0.5,
            'bounciness': 0.3,
            'roughness': 0.5
        },
        Nature.GLASS: {
            'shininess': 128.0,
            'transparency': 0.25,
            'specular': (1.0, 1.0, 1.0, 1.0),
            'ambient': (0.1, 0.1, 0.15, 0.3),
            'emission': (0.05, 0.05, 0.1, 1.0),
            'force_color': (0.7, 0.8, 0.9, 0.3),
            'friction': 0.1,
            'bounciness': 0.1,
            'roughness': 0.0
        },
        Nature.GRASS: {
            'shininess': 10.0,
            'transparency': 1.0,
            'specular': (0.1, 0.15, 0.1, 1.0),
            'ambient': (0.1, 0.2, 0.05, 1.0),
            'emission': (0.0, 0.02, 0.0, 1.0),
            'force_color': Colors.GRASS_COLOR,
            'friction': 0.8,
            'bounciness': 0.2,
            'roughness': 0.9
        },
        Nature.STONE: {
            'shininess': 15.0,
            'transparency': 1.0,
            'specular': (0.2, 0.2, 0.2, 1.0),
            'ambient': (0.15, 0.15, 0.15, 1.0),
            'emission': (0.0, 0.0, 0.0, 1.0),
            'force_color': Colors.STONE,
            'friction': 0.7,
            'bounciness': 0.1,
            'roughness': 0.8
        },
        Nature.PLANKS: {
            'shininess': 20.0,
            'transparency': 1.0,
            'specular': (0.25, 0.18, 0.1, 1.0),
            'ambient': (0.15, 0.1, 0.05, 1.0),
            'emission': (0.0, 0.0, 0.0, 1.0),
            'force_color': Colors.WOOD,
            'friction': 0.6,
            'bounciness': 0.25,
            'roughness': 0.7
        },
        Nature.METAL: {
            'shininess': 100.0,
            'transparency': 1.0,
            'specular': (0.95, 0.95, 0.95, 1.0),
            'ambient': (0.25, 0.25, 0.3, 1.0),
            'emission': (0.02, 0.02, 0.03, 1.0),
            'force_color': (0.7, 0.7, 0.75, 1.0),
            'friction': 0.3,
            'bounciness': 0.5,
            'roughness': 0.15
        },
        Nature.SOUND: {
            'shininess': 30.0,
            'transparency': 1.0,
            'specular': (0.3, 0.3, 0.3, 1.0),
            'ambient': (0.2, 0.2, 0.2, 1.0),
            'emission': (0.0, 0.0, 0.0, 1.0),
            'friction': 0.5,
            'bounciness': 0.3,
            'roughness': 0.5
        },
        Nature.ASPHALT: {
            'shininess': 5.0,
            'transparency': 1.0,
            'specular': (0.08, 0.08, 0.08, 1.0),
            'ambient': (0.05, 0.05, 0.06, 1.0),
            'emission': (0.0, 0.0, 0.0, 1.0),
            'force_color': Colors.ASPHALT,
            'friction': 0.9,
            'bounciness': 0.05,
            'roughness': 0.95
        },
        Nature.GRAVEL: {
            'shininess': 3.0,
            'transparency': 1.0,
            'specular': (0.05, 0.05, 0.05, 1.0),
            'ambient': (0.12, 0.1, 0.08, 1.0),
            'emission': (0.0, 0.0, 0.0, 1.0),
            'force_color': Colors.GRAVEL,
            'friction': 0.95,
            'bounciness': 0.02,
            'roughness': 1.0
        }
    }
    
    @classmethod
    def get(cls, nature):
        if nature is None:
            return cls.PROPS[Nature.NONE]
        return cls.PROPS.get(nature, cls.PROPS[Nature.NONE])


# ==================== УЛУЧШЕННЫЙ СКАЙБОКС ====================

class Skybox:
    """Улучшенный скайбокс с градиентом"""
    
    def __init__(self):
        self._color = Colors.LIGHTBLUE
        self._horizon_color = None
        self._ground_color = None
        self._sun_pos = [100, 80, 50]
        self._stars = []
        self._generate_stars()
    
    def _generate_stars(self):
        """Генерация звёзд для ночного неба"""
        random.seed(42)
        self._stars = []
        for _ in range(200):
            theta = random.uniform(0, 2 * math.pi)
            phi = random.uniform(0.1, math.pi / 2)
            r = 400
            x = r * math.sin(phi) * math.cos(theta)
            y = r * math.cos(phi)
            z = r * math.sin(phi) * math.sin(theta)
            brightness = random.uniform(0.5, 1.0)
            self._stars.append((x, y, z, brightness))
    
    def set_color(self, color):
        """Установить цвет неба"""
        self._color = Colors.get(color)
        
        # Автоматические цвета горизонта и земли
        r, g, b, a = self._color
        self._horizon_color = (
            min(1.0, r * 1.3 + 0.1),
            min(1.0, g * 1.2 + 0.1),
            min(1.0, b * 1.1 + 0.15),
            1.0
        )
        self._ground_color = (
            r * 0.3 + 0.1,
            g * 0.4 + 0.15,
            b * 0.3 + 0.1,
            1.0
        )
    
    def render(self, camera_pos):
        """Отрисовка скайбокса"""
        glPushMatrix()
        glPushAttrib(GL_ALL_ATTRIB_BITS)
        
        # Отключаем запись в буфер глубины
        glDepthMask(GL_FALSE)
        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)
        
        # Позиционируем относительно камеры
        glTranslatef(camera_pos[0], camera_pos[1], camera_pos[2])
        
        # Рисуем сферу неба с градиентом
        self._render_sky_dome()
        
        # Рисуем солнце
        self._render_sun()
        
        # Рисуем звёзды (если небо тёмное)
        if self._color[0] < 0.3 and self._color[1] < 0.3 and self._color[2] < 0.4:
            self._render_stars()
        
        glPopAttrib()
        glPopMatrix()
    
    def _render_sky_dome(self):
        """Отрисовка купола неба"""
        radius = 300
        slices = 32
        stacks = 16
        
        for i in range(stacks):
            lat0 = math.pi * (0.5 - float(i) / stacks)
            lat1 = math.pi * (0.5 - float(i + 1) / stacks)
            
            y0 = radius * math.sin(lat0)
            y1 = radius * math.sin(lat1)
            r0 = radius * math.cos(lat0)
            r1 = radius * math.cos(lat1)
            
            # Интерполяция цвета по высоте
            t0 = (math.sin(lat0) + 1) / 2
            t1 = (math.sin(lat1) + 1) / 2
            
            glBegin(GL_QUAD_STRIP)
            for j in range(slices + 1):
                lng = 2 * math.pi * float(j) / slices
                x = math.cos(lng)
                z = math.sin(lng)
                
                # Цвет для верхней точки
                c0 = self._lerp_color(self._ground_color, self._color, t0)
                if t0 > 0.5:
                    c0 = self._lerp_color(self._horizon_color, self._color, (t0 - 0.5) * 2)
                
                # Цвет для нижней точки
                c1 = self._lerp_color(self._ground_color, self._color, t1)
                if t1 > 0.5:
                    c1 = self._lerp_color(self._horizon_color, self._color, (t1 - 0.5) * 2)
                
                glColor4fv(c0)
                glVertex3f(x * r0, y0, z * r0)
                
                glColor4fv(c1)
                glVertex3f(x * r1, y1, z * r1)
            glEnd()
    
    def _render_sun(self):
        """Отрисовка солнца"""
        glPushMatrix()
        glTranslatef(*self._sun_pos)
        
        # Свечение
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)
        
        # Внешнее свечение
        glColor4f(1.0, 0.9, 0.6, 0.2)
        self._draw_circle(25)
        
        glColor4f(1.0, 0.95, 0.7, 0.4)
        self._draw_circle(15)
        
        # Ядро солнца
        glColor4f(1.0, 1.0, 0.9, 1.0)
        self._draw_circle(8)
        
        glDisable(GL_BLEND)
        glPopMatrix()
    
    def _render_stars(self):
        """Отрисовка звёзд"""
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)
        glPointSize(2.0)
        
        glBegin(GL_POINTS)
        for x, y, z, brightness in self._stars:
            glColor4f(brightness, brightness, brightness * 0.9, brightness)
            glVertex3f(x, y, z)
        glEnd()
        
        glDisable(GL_BLEND)
    
    def _draw_circle(self, radius):
        """Отрисовка круга (для солнца)"""
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)
        for i in range(33):
            angle = 2 * math.pi * i / 32
            glVertex3f(radius * math.cos(angle), radius * math.sin(angle), 0)
        glEnd()
    
    def _lerp_color(self, c1, c2, t):
        """Линейная интерполяция цветов"""
        t = max(0, min(1, t))
        return (
            c1[0] + (c2[0] - c1[0]) * t,
            c1[1] + (c2[1] - c1[1]) * t,
            c1[2] + (c2[2] - c1[2]) * t,
            c1[3] + (c2[3] - c1[3]) * t
        )

_skybox = Skybox()


# ==================== УЛУЧШЕННАЯ ФИЗИКА ====================

class PhysicsEngine:
    """Улучшенный физический движок"""
    
    def __init__(self):
        self.gravity = -15.0
        self.air_resistance = 0.02
        self.substeps = 4
        self.ground_level = 0.0
    
    def update(self, obj, dt):
        """Обновление физики объекта"""
        if not obj._physics:
            return
        
        # Подшаги для стабильности
        sub_dt = dt / self.substeps
        
        for _ in range(self.substeps):
            self._physics_step(obj, sub_dt)
    
    def _physics_step(self, obj, dt):
        """Один шаг физики"""
        props = MaterialProperties.get(obj._nature)
        friction = props.get('friction', 0.5)
        bounciness = props.get('bounciness', 0.3)
        
        # Масса и инерция
        mass = getattr(obj, '_mass', 1.0)
        inv_mass = 1.0 / max(0.01, mass)
        
        # Гравитация
        if not obj._grounded:
            obj._vel[1] += self.gravity * dt
        
        # Сопротивление воздуха
        for i in range(3):
            obj._vel[i] *= (1.0 - self.air_resistance)
        
        # Обновление позиции
        for i in range(3):
            obj._pos[i] += obj._vel[i] * dt
        
        # Коллизия с землёй
        obj_radius = max(obj._scl) * 0.5
        ground = self.ground_level + obj_radius
        
        if obj._pos[1] < ground:
            obj._pos[1] = ground
            
            # Отскок
            if obj._vel[1] < -0.5:
                obj._vel[1] = -obj._vel[1] * bounciness * obj._bounciness
                
                # Звук удара (опционально)
                if abs(obj._vel[1]) > 2:
                    pass  # Можно добавить звук
            else:
                obj._vel[1] = 0
            
            obj._grounded = True
            
            # Трение на земле
            total_friction = friction * obj._friction
            obj._vel[0] *= (1.0 - total_friction * dt * 10)
            obj._vel[2] *= (1.0 - total_friction * dt * 10)
        else:
            obj._grounded = False
        
        # Затухание маленьких скоростей
        for i in range(3):
            if abs(obj._vel[i]) < 0.01:
                obj._vel[i] = 0

_physics = PhysicsEngine()


# ==================== ГЕОМЕТРИЯ ====================

class Geometry:
    
    @staticmethod
    def draw_cube():
        vertices = [
            (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5),
            (-0.5, -0.5, -0.5), (-0.5, 0.5, -0.5), (0.5, 0.5, -0.5), (0.5, -0.5, -0.5)
        ]
        faces = [(0,1,2,3), (7,6,5,4), (3,2,6,5), (4,7,1,0), (1,7,6,2), (4,0,3,5)]
        normals = [(0,0,1), (0,0,-1), (0,1,0), (0,-1,0), (1,0,0), (-1,0,0)]
        
        glBegin(GL_QUADS)
        for i, face in enumerate(faces):
            glNormal3fv(normals[i])
            for vi in face:
                glVertex3fv(vertices[vi])
        glEnd()
    
    @staticmethod
    def draw_sphere(radius=0.5, slices=32, stacks=32):
        for i in range(stacks):
            lat0 = math.pi * (-0.5 + float(i) / stacks)
            lat1 = math.pi * (-0.5 + float(i + 1) / stacks)
            z0, zr0 = radius * math.sin(lat0), radius * math.cos(lat0)
            z1, zr1 = radius * math.sin(lat1), radius * math.cos(lat1)
            
            glBegin(GL_QUAD_STRIP)
            for j in range(slices + 1):
                lng = 2 * math.pi * float(j) / slices
                x, y = math.cos(lng), math.sin(lng)
                glNormal3f(x * zr0 / radius, y * zr0 / radius, z0 / radius)
                glVertex3f(x * zr0, y * zr0, z0)
                glNormal3f(x * zr1 / radius, y * zr1 / radius, z1 / radius)
                glVertex3f(x * zr1, y * zr1, z1)
            glEnd()
    
    @staticmethod
    def draw_torus(outer=0.4, inner=0.15, slices=32, loops=24):
        for i in range(loops):
            t0 = 2 * math.pi * i / loops
            t1 = 2 * math.pi * (i + 1) / loops
            glBegin(GL_QUAD_STRIP)
            for j in range(slices + 1):
                phi = 2 * math.pi * j / slices
                for t in [t0, t1]:
                    x = (outer + inner * math.cos(phi)) * math.cos(t)
                    y = (outer + inner * math.cos(phi)) * math.sin(t)
                    z = inner * math.sin(phi)
                    nx = math.cos(phi) * math.cos(t)
                    ny = math.cos(phi) * math.sin(t)
                    nz = math.sin(phi)
                    glNormal3f(nx, ny, nz)
                    glVertex3f(x, y, z)
            glEnd()
    
    @staticmethod
    def draw_rectangle(w=1, h=1, d=1):
        glPushMatrix()
        glScalef(w, h, d)
        Geometry.draw_cube()
        glPopMatrix()
    
    @staticmethod
    def draw_triangle():
        glBegin(GL_TRIANGLES)
        # Грани пирамиды
        faces = [
            ((0, 0.447, 0.894), [(0, 0.5, 0), (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5)]),
            ((0.894, 0.447, 0), [(0, 0.5, 0), (0.5, -0.5, 0.5), (0.5, -0.5, -0.5)]),
            ((0, 0.447, -0.894), [(0, 0.5, 0), (0.5, -0.5, -0.5), (-0.5, -0.5, -0.5)]),
            ((-0.894, 0.447, 0), [(0, 0.5, 0), (-0.5, -0.5, -0.5), (-0.5, -0.5, 0.5)])
        ]
        for normal, verts in faces:
            glNormal3fv(normal)
            for v in verts:
                glVertex3fv(v)
        glEnd()
        
        # Основание
        glBegin(GL_QUADS)
        glNormal3f(0, -1, 0)
        for v in [(-0.5, -0.5, 0.5), (-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, -0.5, 0.5)]:
            glVertex3fv(v)
        glEnd()
    
    @staticmethod
    def draw_unsphere():
        Geometry.draw_torus(0.4, 0.15)
    
    @staticmethod
    def draw_wheel():
        Geometry.draw_torus(0.35, 0.12)
    
    @staticmethod
    def draw_glass():
        h, rb, rt, s = 1.0, 0.25, 0.35, 32
        
        # Внешняя стенка
        glBegin(GL_QUAD_STRIP)
        for i in range(s + 1):
            a = 2 * math.pi * i / s
            c, sn = math.cos(a), math.sin(a)
            glNormal3f(c, 0, sn)
            glVertex3f(rb * c, -h/2, rb * sn)
            glVertex3f(rt * c, h/2, rt * sn)
        glEnd()
        
        # Дно
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0, -1, 0)
        glVertex3f(0, -h/2 + 0.03, 0)
        for i in range(s + 1):
            a = 2 * math.pi * i / s
            glVertex3f(rb * 0.85 * math.cos(a), -h/2 + 0.03, rb * 0.85 * math.sin(a))
        glEnd()
        
        # Внутренняя стенка
        glBegin(GL_QUAD_STRIP)
        for i in range(s + 1):
            a = 2 * math.pi * i / s
            c, sn = math.cos(a), math.sin(a)
            ri_b, ri_t = rb * 0.85, rt * 0.9
            glNormal3f(-c, 0, -sn)
            glVertex3f(ri_t * c, h/2, ri_t * sn)
            glVertex3f(ri_b * c, -h/2 + 0.03, ri_b * sn)
        glEnd()
    
    @staticmethod
    def draw_plane(w=10, d=10):
        # Плоскость с сеткой для лучшего освещения
        segments = 10
        sw, sd = w / segments, d / segments
        
        glBegin(GL_QUADS)
        glNormal3f(0, 1, 0)
        for i in range(segments):
            for j in range(segments):
                x0, z0 = -w/2 + i * sw, -d/2 + j * sd
                x1, z1 = x0 + sw, z0 + sd
                glVertex3f(x0, 0, z0)
                glVertex3f(x0, 0, z1)
                glVertex3f(x1, 0, z1)
                glVertex3f(x1, 0, z0)
        glEnd()


# ==================== ЗАГРУЗЧИК МОДЕЛЕЙ ====================

class ModelLoader:
    @staticmethod
    def load_obj(path):
        verts, norms, faces = [], [], []
        if not os.path.exists(path):
            print(f"[ОШИБКА] Файл не найден: {path}")
            return {'vertices': [], 'normals': [], 'faces': []}
        try:
            with open(path, 'r') as f:
                for line in f:
                    p = line.strip().split()
                    if not p:
                        continue
                    if p[0] == 'v' and len(p) >= 4:
                        verts.append([float(p[1]), float(p[2]), float(p[3])])
                    elif p[0] == 'vn' and len(p) >= 4:
                        norms.append([float(p[1]), float(p[2]), float(p[3])])
                    elif p[0] == 'f':
                        face = []
                        for x in p[1:]:
                            idx = x.split('/')
                            vi = int(idx[0]) - 1
                            ni = int(idx[2]) - 1 if len(idx) > 2 and idx[2] else -1
                            face.append((vi, ni))
                        faces.append(face)
            print(f"[OK] Модель: {path} ({len(verts)} вершин)")
        except Exception as e:
            print(f"[ОШИБКА] {e}")
        return {'vertices': verts, 'normals': norms, 'faces': faces}
    
    @staticmethod
    def draw_obj(data):
        v = data.get('vertices', [])
        n = data.get('normals', [])
        f = data.get('faces', [])
        for face in f:
            glBegin(GL_POLYGON)
            for vi, ni in face:
                if 0 <= ni < len(n):
                    glNormal3fv(n[ni])
                if 0 <= vi < len(v):
                    glVertex3fv(v[vi])
            glEnd()


# ==================== ДЕЙСТВИЯ И АНИМАЦИИ ====================

class Action:
    pass

class ForwardAction(Action):
    def __init__(self, d):
        self.distance = d

class RightAction(Action):
    def __init__(self, a):
        self.angle = a

class UpAction(Action):
    def __init__(self, d):
        self.distance = d

class StrafeAction(Action):
    def __init__(self, d):
        self.distance = d

def forward(d):
    return ForwardAction(d)

def right(a):
    return RightAction(a)

def up(d):
    return UpAction(d)

def strafe(d):
    return StrafeAction(d)

inf = float('inf')


class Animation:
    def __init__(self, action, loops=1):
        self.action = action
        self.loops = loops
        self.current = 0
        self.progress = 0
        self.playing = True
    
    def update(self, dt):
        if not self.playing:
            return False
        self.progress += dt * 2
        if self.progress >= 1:
            self.progress = 0
            if self.loops != inf:
                self.current += 1
                if self.current >= self.loops:
                    self.playing = False
                    return False
        return True


# ==================== КАМЕРА ====================

class Camera3D:
    def __init__(self):
        self._pos = [0.0, 2.0, 5.0]
        self._rot = [0.0, 0.0]  # pitch, yaw
        self._controls = {}
        self._mode = 1
        self._avatar = 'sphere'
        self._color = "white"
        self._dist = 5.0
        self._height = 2.0
        self._sens = 0.15
        self._active = False
        self._smooth_factor = 0.15
        self._target_rot = [0.0, 0.0]
    
    @property
    def color(self):
        return self._color
    
    @color.setter
    def color(self, v):
        self._color = v
    
    def coordinates(self, coordinates=None, right=None):
        if coordinates:
            self._pos = [float(c) for c in coordinates]
        if right:
            self._rot = [float(right[0]) if len(right) > 0 else 0,
                        float(right[1]) if len(right) > 1 else 0]
            self._target_rot = self._rot.copy()
        return self
    
    def controller(self, **c):
        self._controls = c
        return self
    
    def camera(self, model=None):
        if model:
            self._avatar = model.__name__ if callable(model) else str(model)
        return self
    
    def set_first_person(self):
        self._mode = 1
        self._active = True
        _scene.set_camera(self)
        print("[OK] Камера: 1-е лицо")
        return self
    
    def set_third_person(self):
        self._mode = 3
        self._active = True
        _scene.set_camera(self)
        print("[OK] Камера: 3-е лицо")
        return self
    
    @property
    def first_person(self):
        return self.set_first_person()
    
    @property
    def third_person(self):
        return self.set_third_person()
    
    def handle_input(self, key, dt=0.016):
        if key in self._controls:
            self._apply(self._controls[key], dt)
    
    def _apply(self, action, dt):
        spd = dt * 60
        if isinstance(action, ForwardAction):
            rad = math.radians(self._rot[1])
            m = action.distance * 0.015 * spd
            self._pos[0] += m * math.sin(rad)
            self._pos[2] -= m * math.cos(rad)
        elif isinstance(action, RightAction):
            self._target_rot[1] += action.angle * spd * 0.03
        elif isinstance(action, UpAction):
            self._pos[1] += action.distance * 0.015 * spd
        elif isinstance(action, StrafeAction):
            rad = math.radians(self._rot[1] + 90)
            m = action.distance * 0.015 * spd
            self._pos[0] += m * math.sin(rad)
            self._pos[2] -= m * math.cos(rad)
    
    def handle_mouse(self, rx, ry):
        self._target_rot[1] += rx * self._sens
        self._target_rot[0] = max(-89, min(89, self._target_rot[0] + ry * self._sens))
    
    def update(self, dt):
        # Плавное вращение
        for i in range(2):
            diff = self._target_rot[i] - self._rot[i]
            self._rot[i] += diff * self._smooth_factor
    
    def get_view(self):
        if self._mode == 3:
            ry = math.radians(self._rot[1])
            rp = math.radians(self._rot[0])
            cx = self._pos[0] - self._dist * math.sin(ry) * math.cos(rp)
            cy = self._pos[1] + self._height + self._dist * math.sin(rp)
            cz = self._pos[2] + self._dist * math.cos(ry) * math.cos(rp)
            return [cx, cy, cz], self._pos.copy()
        else:
            ry = math.radians(self._rot[1])
            rp = math.radians(self._rot[0])
            lx = self._pos[0] + 10 * math.sin(ry) * math.cos(rp)
            ly = self._pos[1] - 10 * math.sin(rp)
            lz = self._pos[2] - 10 * math.cos(ry) * math.cos(rp)
            return self._pos.copy(), [lx, ly, lz]
    
    def render_avatar(self):
        if self._mode != 3:
            return
        
        glPushMatrix()
        glTranslatef(*self._pos)
        glRotatef(-self._rot[1], 0, 1, 0)
        
        color = Colors.get(self._color)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, color)
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.5, 0.5, 0.5, 1.0))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 50)
        
        if self._avatar.lower() == 'sphere':
            Geometry.draw_sphere(0.5)
        elif self._avatar.lower() == 'cube':
            Geometry.draw_cube()
        else:
            Geometry.draw_sphere(0.5)
        
        glPopMatrix()


def camera(name=None):
    return Camera3D()


# ==================== 3D ОБЪЕКТ ====================

class Model3D:
    def __init__(self, mtype):
        self.mtype = mtype
        self._color = "white"
        self._nature = None
        self._sound = None
        self._pos = [0.0, 0.0, 0.0]
        self._rot = [0.0, 0.0, 0.0]
        self._scl = [1.0, 1.0, 1.0]
        self._collision = False
        self._physics = False
        self._controls = {}
        self._anims = []
        self._data = None
        self._plane = (10.0, 10.0)
        self._spawned = False
        self._vel = [0.0, 0.0, 0.0]
        self._grounded = False
        self._shadow = True
        
        # Физические свойства
        self._mass = 1.0
        self._friction = 0.5
        self._bounciness = 0.3
    
    @property
    def color(self):
        return self._color
    
    @color.setter
    def color(self, v):
        self._color = v
    
    @property
    def nature(self):
        return self._nature
    
    @nature.setter
    def nature(self, v):
        if isinstance(v, str):
            try:
                self._nature = Nature(v.lower())
                # Применяем физические свойства материала
                props = MaterialProperties.get(self._nature)
                self._friction = props.get('friction', 0.5)
                self._bounciness = props.get('bounciness', 0.3)
            except:
                self._nature = Nature.NONE
        else:
            self._nature = v if isinstance(v, Nature) else Nature.NONE
    
    @property
    def sound(self):
        return self._sound
    
    @sound.setter
    def sound(self, v):
        self._sound = v
    
    @property
    def collision(self):
        return self._collision
    
    @collision.setter
    def collision(self, v):
        self._collision = bool(v)
    
    @property
    def physics(self):
        return self._physics
    
    @physics.setter
    def physics(self, v):
        self._physics = bool(v)
    
    @property
    def mass(self):
        return self._mass
    
    @mass.setter
    def mass(self, v):
        self._mass = max(0.01, float(v))
    
    @property
    def friction(self):
        return self._friction
    
    @friction.setter
    def friction(self, v):
        self._friction = max(0, min(1, float(v)))
    
    @property
    def bounciness(self):
        return self._bounciness
    
    @bounciness.setter
    def bounciness(self, v):
        self._bounciness = max(0, min(1, float(v)))
    
    @property
    def spawn(self):
        self._spawned = True
        _scene.add(self)
        return self
    
    def coordinates(self, coordinates=None, right=None, scale=None):
        if coordinates:
            self._pos = [float(c) for c in coordinates]
        if right:
            self._rot = [float(r) for r in right]
        if scale:
            self._scl = [float(s) for s in scale]
        return self
    
    def controller(self, **c):
        self._controls = c
        return self
    
    def animation(self, action, loops=1):
        self._anims.append(Animation(action, loops))
        return self
    
    def handle_input(self, key):
        if key in self._controls:
            self._apply(self._controls[key])
            if self._nature == Nature.SOUND and self._sound and PYDUB_AVAILABLE:
                threading.Thread(target=lambda: play(self._sound), daemon=True).start()
    
    def _apply(self, action):
        if isinstance(action, ForwardAction):
            rad = math.radians(self._rot[1])
            self._pos[0] += action.distance * 0.01 * math.sin(rad)
            self._pos[2] += action.distance * 0.01 * math.cos(rad)
        elif isinstance(action, RightAction):
            self._rot[1] += action.angle
        elif isinstance(action, UpAction):
            self._pos[1] += action.distance * 0.01
    
    def update(self, dt):
        # Анимации
        for a in self._anims:
            if a.update(dt):
                self._apply(a.action)
        
        # Физика
        if self._physics:
            _physics.update(self, dt)
    
    def get_color(self):
        """Получить цвет с учётом материала"""
        if self._nature:
            props = MaterialProperties.get(self._nature)
            if 'force_color' in props:
                return props['force_color']
        
        if isinstance(self._color, ChessColor):
            return self._color.color1
        
        return Colors.get(self._color)
    
    def render(self):
        if not self._spawned:
            return
        
        glPushMatrix()
        glPushAttrib(GL_LIGHTING_BIT | GL_ENABLE_BIT)
        
        glTranslatef(*self._pos)
        glRotatef(self._rot[0], 1, 0, 0)
        glRotatef(self._rot[1], 0, 1, 0)
        glRotatef(self._rot[2], 0, 0, 1)
        glScalef(*self._scl)
        
        # Получаем свойства материала
        props = MaterialProperties.get(self._nature)
        color = self.get_color()
        
        # Применяем материал
        if props['transparency'] < 1:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(GL_FALSE)
            color = (*color[:3], props['transparency'])
        
        # Устанавливаем все параметры материала
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, props['ambient'])
        glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, color)
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, props['specular'])
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, props['emission'])
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, props['shininess'])
        
        # Отрисовка
        self._draw()
        
        if props['transparency'] < 1:
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
        
        glPopAttrib()
        glPopMatrix()
    
    def _draw(self):
        m = {
            'cube': Geometry.draw_cube,
            'rectangle': Geometry.draw_rectangle,
            'triangle': Geometry.draw_triangle,
            'sphere': Geometry.draw_sphere,
            'unsphere': Geometry.draw_unsphere,
            'glass': Geometry.draw_glass,
            'wheel': Geometry.draw_wheel
        }
        if self.mtype in m:
            m[self.mtype]()
        elif self.mtype == 'plane':
            Geometry.draw_plane(*self._plane)
        elif self.mtype == 'custom' and self._data:
            ModelLoader.draw_obj(self._data)
    
    def render_shadow(self):
        if not self._spawned or not self._shadow or not _config.shadows_enabled:
            return
        if self.mtype == 'plane':
            return
        
        glPushMatrix()
        glPushAttrib(GL_ALL_ATTRIB_BITS)
        
        # Проекция тени
        light_y = 10.0
        t = self._pos[1] / light_y
        sx = self._pos[0] * (1 - t) + 5 * t
        sz = self._pos[2] * (1 - t) + 5 * t
        
        # Размер тени зависит от высоты
        shadow_scale = 1.0 + self._pos[1] * 0.1
        alpha = max(0.1, 0.4 - self._pos[1] * 0.03)
        
        glTranslatef(sx, 0.02, sz)
        glScalef(self._scl[0] * shadow_scale, 0.01, self._scl[2] * shadow_scale)
        glRotatef(self._rot[1], 0, 1, 0)
        
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(0, 0, 0, alpha)
        
        # Мягкая тень (эллипс)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)
        for i in range(33):
            a = 2 * math.pi * i / 32
            glVertex3f(0.5 * math.cos(a), 0, 0.4 * math.sin(a))
        glEnd()
        
        glPopAttrib()
        glPopMatrix()


# ==================== ФАБРИКИ ====================

def cube(n=None):
    return Model3D('cube')

def rectangle(n=None):
    return Model3D('rectangle')

def triangle(n=None):
    return Model3D('triangle')

def sphere(n=None):
    return Model3D('sphere')

def unsphere(n=None):
    return Model3D('unsphere')

def wheel(n=None):
    return Model3D('wheel')

def plane(n=None, width=10, depth=10):
    m = Model3D('plane')
    m._plane = (width, depth)
    m._shadow = False
    return m


class GlassFactory:
    @property
    def model(self):
        return Model3D('glass')

glass = GlassFactory()


class ModelFile:
    @staticmethod
    def load(path):
        m = Model3D('custom')
        m._data = ModelLoader.load_obj(path)
        return m

model = ModelFile()


# ==================== СЦЕНА ====================

class Scene:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance
    
    def _init(self):
        self.objects = []
        self.cam = None
        self.def_pos = [0.0, 5.0, 15.0]
        self.def_rot = [20.0, 0.0]
        self.clock = None
        self.running = False
        self.w, self.h = 800, 600
        self.fps_history = []
    
    def add(self, obj):
        if obj not in self.objects:
            self.objects.append(obj)
    
    def set_void(self, c):
        color = c[0] if isinstance(c, list) else c
        _skybox.set_color(color)
    
    def set_camera(self, c):
        self.cam = c
    
    def init_gl(self):
        # Базовые настройки
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_LIGHT1)
        glEnable(GL_COLOR_MATERIAL)
        glEnable(GL_NORMALIZE)
        glShadeModel(GL_SMOOTH)
        glEnable(GL_MULTISAMPLE)
        
        # Главный свет (солнце)
        glLightfv(GL_LIGHT0, GL_POSITION, [5.0, 10.0, 5.0, 0.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.25, 0.25, 0.27, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.9, 0.85, 0.8, 1.0])
        glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 0.95, 0.9, 1.0])
        
        # Заполняющий свет
        glLightfv(GL_LIGHT1, GL_POSITION, [-5.0, 3.0, -5.0, 0.0])
        glLightfv(GL_LIGHT1, GL_AMBIENT, [0.0, 0.0, 0.0, 1.0])
        glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.2, 0.25, 0.3, 1.0])
        glLightfv(GL_LIGHT1, GL_SPECULAR, [0.1, 0.1, 0.15, 1.0])
        
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Анизотропная фильтрация
        if _config.anisotropic_filter:
            try:
                max_aniso = glGetFloatv(GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT)
                _config.anisotropic_level = min(16.0, max_aniso)
                print(f"[OK] Анизотропная фильтрация: {_config.anisotropic_level}x")
            except Exception as e:
                print(f"[WARN] Анизотропия недоступна: {e}")
        
        # Туман для глубины
        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_EXP2)
        glFogfv(GL_FOG_COLOR, [0.6, 0.7, 0.8, 1.0])
        glFogf(GL_FOG_DENSITY, 0.008)
        
        # Перспектива
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(60, self.w / self.h, 0.1, 500)
        glMatrixMode(GL_MODELVIEW)
        
        # Хинты качества
        glHint(GL_PERSPECTIVE_CORRECTION_HINT, GL_NICEST)
        glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        glHint(GL_POLYGON_SMOOTH_HINT, GL_NICEST)
    
    def render(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Получаем позицию камеры
        if self.cam:
            cp, la = self.cam.get_view()
            gluLookAt(*cp, *la, 0, 1, 0)
            cam_pos = cp
        else:
            glRotatef(self.def_rot[0], 1, 0, 0)
            glRotatef(self.def_rot[1], 0, 1, 0)
            glTranslatef(-self.def_pos[0], -self.def_pos[1], -self.def_pos[2])
            cam_pos = self.def_pos
        
        # Скайбокс
        _skybox.render(cam_pos)
        
        # Восстанавливаем состояние после скайбокса
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glDepthMask(GL_TRUE)
        
        # Аватар камеры
        if self.cam:
            self.cam.render_avatar()
        
        # Тени
        if _config.shadows_enabled:
            for o in self.objects:
                o.render_shadow()
        
        # Wireframe режим
        if _config.wireframe:
            glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
        
        # Объекты (сначала непрозрачные)
        opaque = [o for o in self.objects if not self._is_transparent(o)]
        transparent = [o for o in self.objects if self._is_transparent(o)]
        
        for o in opaque:
            o.render()
        
        # Затем прозрачные (отсортированные по расстоянию)
        if transparent:
            transparent.sort(key=lambda o: -self._distance_to_camera(o, cam_pos))
            for o in transparent:
                o.render()
        
        if _config.wireframe:
            glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
        
        # FPS
        if _config.show_fps and self.fps_history:
            avg_fps = sum(self.fps_history) / len(self.fps_history)
            pygame.display.set_caption(f"3DCompiler - FPS: {avg_fps:.1f}")
    
    def _is_transparent(self, obj):
        if obj._nature:
            props = MaterialProperties.get(obj._nature)
            return props.get('transparency', 1.0) < 1.0
        return False
    
    def _distance_to_camera(self, obj, cam_pos):
        dx = obj._pos[0] - cam_pos[0]
        dy = obj._pos[1] - cam_pos[1]
        dz = obj._pos[2] - cam_pos[2]
        return dx*dx + dy*dy + dz*dz
    
    def update(self, dt):
        # Обновление камеры
        if self.cam:
            self.cam.update(dt)
        
        # Многопоточное обновление объектов
        if _config.multithreading_enabled:
            _thread_manager.submit_tasks(lambda o: o.update(dt), self.objects)
        else:
            for o in self.objects:
                o.update(dt)
    
    def events(self):
        for e in pygame.event.get():
            if e.type == QUIT:
                return False
            if e.type == KEYDOWN:
                if e.key == K_ESCAPE:
                    return False
                elif e.key == K_F1:
                    _config.show_fps = not _config.show_fps
                    print(f"[OK] FPS: {'показан' if _config.show_fps else 'скрыт'}")
                elif e.key == K_F2:
                    _config.wireframe = not _config.wireframe
                    print(f"[OK] Wireframe: {'вкл' if _config.wireframe else 'выкл'}")
        
        keys = pygame.key.get_pressed()
        dt = self.clock.get_time() / 1000.0 if self.clock else 0.016
        kmap = {K_w: 'w', K_s: 's', K_a: 'a', K_d: 'd', K_SPACE: 'space', K_LSHIFT: 'shift'}
        
        if self.cam:
            for k, n in kmap.items():
                if keys[k]:
                    self.cam.handle_input(n, dt)
            if pygame.mouse.get_pressed()[2]:
                r = pygame.mouse.get_rel()
                self.cam.handle_mouse(r[0], r[1])
            else:
                pygame.mouse.get_rel()
        else:
            spd = 8 * dt
            if keys[K_w]:
                self.def_pos[2] -= spd
            if keys[K_s]:
                self.def_pos[2] += spd
            if keys[K_a]:
                self.def_pos[0] -= spd
            if keys[K_d]:
                self.def_pos[0] += spd
            if keys[K_SPACE]:
                self.def_pos[1] += spd
            if keys[K_LSHIFT]:
                self.def_pos[1] -= spd
            if pygame.mouse.get_pressed()[2]:
                r = pygame.mouse.get_rel()
                self.def_rot[1] += r[0] * 0.2
                self.def_rot[0] = max(-89, min(89, self.def_rot[0] + r[1] * 0.2))
            else:
                pygame.mouse.get_rel()
        
        for o in self.objects:
            for k, n in kmap.items():
                if keys[k]:
                    o.handle_input(n)
        
        return True
    
    def run(self, w=800, h=600, title="3DCompiler"):
        self.w, self.h = w, h
        
        pygame.init()
        pygame.display.set_caption(title)
        
        # Настройки дисплея с мультисемплингом
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)
        
        try:
            pygame.display.set_mode((w, h), DOUBLEBUF | OPENGL)
        except:
            # Fallback без мультисемплинга
            pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 0)
            pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 0)
            pygame.display.set_mode((w, h), DOUBLEBUF | OPENGL)
        
        self.clock = pygame.time.Clock()
        self.init_gl()
        
        print(f"\n[OK] Запуск: {title} ({w}x{h})")
        print("[INFO] F1 - FPS | F2 - Wireframe | ESC - Выход")
        
        self.running = True
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            
            # FPS tracking
            fps = self.clock.get_fps()
            self.fps_history.append(fps)
            if len(self.fps_history) > 60:
                self.fps_history.pop(0)
            
            if not self.events():
                self.running = False
                break
            
            self.update(dt)
            self.render()
            pygame.display.flip()
        
        _thread_manager.disable()
        pygame.quit()
        print("\n[OK] Завершено")

_scene = Scene()


# ==================== API ====================

def void(color='blue'):
    _scene.set_void(color)

def add_model(obj):
    _scene.add(obj)

def run(w=800, h=600, title="3DCompiler"):
    _scene.run(w, h, title)


# ==================== ИНТЕРАКТИВНЫЙ РЕЖИМ ====================

def check_help_command():
    """Проверка команды справки при запуске"""
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ['help', '3d help', '--help', '-h', '?']:
            show_help()
            return True
    return False


# ==================== ИНИЦИАЛИЗАЦИЯ ====================

print("=" * 60)
print("  3DCompiler v3.0")
print("  Введите '3d help' для справки")
print("=" * 60)

if check_help_command():
    sys.exit(0)

_pycache = create_pycache()
print("=" * 60)


# ==================== ТЕСТ (продолжение) ====================

if __name__ == "__main__":
    # Проверяем справку
    if len(sys.argv) > 1 and sys.argv[1].lower() in ['help', '--help', '-h']:
        show_help()
        sys.exit(0)
    
    print("\n[ТЕСТ] Запуск демонстрации 3DCompiler v3.0\n")
    
    # Настройки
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
        s=forward(-100),
        a=right(-80),
        d=right(80),
        space=up(60),
        shift=up(-60)
    )
    K.third_person
    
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
    
    print("\n" + "=" * 60)
    print("  ДЕМОНСТРАЦИЯ 3DCompiler v3.0")
    print("=" * 60)
    print("\n  Объекты на сцене:")
    print("    • Металлическая сфера (падает)")
    print("    • Стеклянный стакан (прозрачный)")
    print("    • Каменный куб")
    print("    • Деревянный куб")
    print("    • Травяная платформа")
    print("    • Гравийная дорожка")
    print("    • Прыгающий красный мяч")
    print("    • Вращающееся колесо")
    print("    • Золотая пирамида")
    print("    • Падающие кубы")
    print("    • Шахматная доска")
    print("    • Вращающийся тор")
    print("\n  Управление:")
    print("    WASD       - движение")
    print("    SPACE      - вверх")
    print("    SHIFT      - вниз")
    print("    ПКМ + мышь - вращение камеры")
    print("    F1         - показать/скрыть FPS")
    print("    F2         - wireframe режим")
    print("    ESC        - выход")
    print("\n" + "=" * 60)
    
    # Запуск
    run(1280, 720, "3DCompiler v3.0 - Демонстрация")
