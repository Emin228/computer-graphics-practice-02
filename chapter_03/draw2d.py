"""Примитивы для плоских рисунков из третьей главы Math for Programmers.

Классы ``Polygon2D``, ``Points2D``, ``Arrow2D`` и ``Segment2D`` описывают
геометрические объекты, а ``draw2d`` передаёт их Matplotlib. Благодаря этому
пример выглядит как перечень точек, отрезков, стрелок и многоугольников, а не
как последовательность низкоуровневых вызовов библиотеки.

В современных версиях Matplotlib параметр ``closed`` конструктора ``Polygon``
разрешено передавать только по имени. В этой копии он записан как
``closed=True``; это небольшое исправление сохраняет исходную заливку
многоугольников.
"""

import numpy as np
from math import sqrt, pi, ceil, floor
import matplotlib
import matplotlib.patches
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.pyplot import xlim, ylim

from colors import *

class Polygon2D():
    """Задаёт границу многоугольника на плоскости.

    ``draw2d`` соединяет вершины по порядку и замыкает контур последним
    отрезком. Если указан ``fill``, внутренняя область контура закрашивается.

    Параметры:
        *vertices: Вершины ``(x, y)`` в порядке обхода.
        color: Цвет контура или ``None``.
        fill: Цвет заливки или ``None``.
        alpha: Прозрачность заливки; сохранена для совместимости с книгой.
    """
    def __init__(self, *vertices, color=blue, fill=None, alpha=0.4):
        self.vertices = vertices
        self.color = color
        self.fill = fill
        self.alpha = alpha

class Points2D():
    """Задаёт несколько отметок на одном плоском рисунке.

    Каждая пара ``(x, y)`` отображается как отдельная точка; линии между
    переданными координатами не проводятся.

    Параметры:
        *vectors: Координаты точек ``(x, y)``.
        color: Цвет точек Matplotlib.
    """
    def __init__(self, *vectors, color=black):
        self.vectors = list(vectors)
        self.color = color

class Arrow2D():
    """Задаёт направленный отрезок на плоскости.

    ``tail`` — точка начала, ``tip`` — точка конца. Тем самым стрелка
    изображает вектор ``tip - tail``. При отсутствии ``tail`` она начинается
    в ``(0, 0)``.

    Параметры:
        tip: Координаты конца стрелки.
        tail: Координаты её начала; по умолчанию — начало координат.
        color: Цвет стрелки.
    """
    def __init__(self, tip, tail=(0,0), color=red):
        self.tip = tip
        self.tail = tail
        self.color = color

class Segment2D():
    """Задаёт отрезок между двумя точками на плоскости.

    ``draw2d`` соединяет ``start_point`` и ``end_point`` одной линией без
    наконечника, поэтому этот объект не задаёт направление.

    Параметры:
        start_point: Начальная точка.
        end_point: Конечная точка.
        color: Цвет линии.
    """
    def __init__(self, start_point, end_point, color=blue):
        self.start_point = start_point
        self.end_point = end_point
        self.color = color

# Эта функция собирает координаты, по которым ``draw2d`` выбирает границы рисунка.
def extract_vectors_2d(objects):
    """Извлекает точки, которыми заданы плоские примитивы.

    Сама функция ничего не рисует. Её результат нужен ``draw2d``, чтобы
    подобрать пределы осей и не обрезать изображение.

    Параметры:
        objects: Объекты ``Polygon2D``, ``Points2D``, ``Arrow2D`` или
            ``Segment2D``. Для стрелки и отрезка выдаются обе их точки.

    Порождает:
        Векторы, по которым ``draw2d`` рассчитывает границы рисунка.

    Исключения:
        TypeError: Если передан объект неподдерживаемого типа.
    """
    for object in objects:
        if type(object) == Polygon2D:
            for v in object.vertices:
                yield v
        elif type(object) == Points2D:
            for v in object.vectors:
                yield v
        elif type(object) == Arrow2D:
            yield object.tip
            yield object.tail
        elif type(object) == Segment2D:
            yield object.start_point
            yield object.end_point
        else:
            raise TypeError("Неизвестный тип геометрического объекта: {}".format(object))

def draw2d(*objects, origin=True, axes=True, grid=(1,1), nice_aspect_ratio=True,
            width=6, save_as=None):
    """Строит плоский рисунок из учебных геометрических объектов.

    Функция определяет границы координатной плоскости по переданным объектам,
    при необходимости добавляет сетку и оси, а затем рисует точки, отрезки,
    стрелки и контуры многоугольников.

    Параметры:
        *objects: Примитивы ``Polygon2D``, ``Points2D``, ``Arrow2D`` и
            ``Segment2D``.
        origin: Показывать ли начало координат.
        axes: Показывать ли оси x и y.
        grid: Шаг сетки либо ``None`` для автоматических границ без сетки.
        nice_aspect_ratio: Подбирать высоту фигуры по диапазону координат.
        width: Ширина фигуры в дюймах.
        save_as: Необязательный путь сохранения изображения.

    Возвращаемое значение:
        Ничего. Matplotlib показывает фигуру вызовом ``plt.show()``.

    Исключения:
        TypeError: Если в ``objects`` встречается неизвестный примитив.
    """

    all_vectors = list(extract_vectors_2d(objects))
    xs, ys = zip(*all_vectors)

    max_x, max_y, min_x, min_y = max(0,*xs), max(0,*ys), min(0,*xs), min(0,*ys)

    #sizing
    if grid:
        x_padding = max(ceil(0.05*(max_x-min_x)), grid[0])
        y_padding = max(ceil(0.05*(max_y-min_y)), grid[1])

        def round_up_to_multiple(val,size):
            return floor((val + size) / size) * size

        def round_down_to_multiple(val,size):
            return -floor((-val - size) / size) * size

        plt.xlim(floor((min_x - x_padding) / grid[0]) * grid[0],
                ceil((max_x + x_padding) / grid[0]) * grid[0])
        plt.ylim(floor((min_y - y_padding) / grid[1]) * grid[1],
                ceil((max_y + y_padding) / grid[1]) * grid[1])
    else:
        x_padding = 0.05 * (max_x-min_x)
        y_padding = 0.05 * (max_y-min_y)

        plt.xlim(min_x-x_padding,max_x+x_padding)
        plt.ylim(min_y-y_padding,max_y+y_padding)

    if origin:
        plt.scatter([0],[0], color='k', marker='x')

    if grid:
        plt.gca().set_xticks(np.arange(plt.xlim()[0],plt.xlim()[1],grid[0]))
        plt.gca().set_yticks(np.arange(plt.ylim()[0],plt.ylim()[1],grid[1]))
        plt.grid(True)
        plt.gca().set_axisbelow(True)

    if axes:
        plt.gca().axhline(linewidth=2, color='k')
        plt.gca().axvline(linewidth=2, color='k')

    for object in objects:
        if type(object) == Polygon2D:
            if object.color:
                for i in range(0,len(object.vertices)):
                    x1, y1 = object.vertices[i]
                    x2, y2 = object.vertices[(i+1)%len(object.vertices)]
                    plt.plot([x1,x2],[y1,y2], color=object.color)
            if object.fill:
                patches = []
                # Раньше ``True`` можно было передавать без имени параметра.
                # Теперь Matplotlib требует явно указать ``closed``.
                poly = Polygon(object.vertices, closed=True)
                patches.append(poly)
                p = PatchCollection(patches, color=object.fill)
                plt.gca().add_collection(p)
        elif type(object) == Points2D:
            xs = [v[0] for v in object.vectors]
            ys = [v[1] for v in object.vectors]
            plt.scatter(xs,ys,color=object.color)
        elif type(object) == Arrow2D:
            tip, tail = object.tip, object.tail
            tip_length = (xlim()[1] - xlim()[0]) / 20.
            length = sqrt((tip[1]-tail[1])**2 + (tip[0]-tail[0])**2)
            new_length = length - tip_length
            new_y = (tip[1] - tail[1]) * (new_length / length)
            new_x = (tip[0] - tail[0]) * (new_length / length)
            plt.gca().arrow(tail[0], tail[1], new_x, new_y,
            head_width=tip_length/1.5, head_length=tip_length,
            fc=object.color, ec=object.color)
        elif type(object) == Segment2D:
            x1, y1 = object.start_point
            x2, y2 = object.end_point
            plt.plot([x1,x2],[y1,y2], color=object.color)
        else:
            raise TypeError("Неизвестный тип геометрического объекта: {}".format(object))

    fig = matplotlib.pyplot.gcf()

    if nice_aspect_ratio:
        coords_height = (ylim()[1] - ylim()[0])
        coords_width = (xlim()[1] - xlim()[0])
        fig.set_size_inches(width , width * coords_height / coords_width)

    if save_as:
        plt.savefig(save_as)

    plt.show()
