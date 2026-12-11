"""Примитивы для пространственных рисунков из третьей главы Math for Programmers.

Классы ``Arrow3D``, ``Points3D``, ``Segment3D``, ``Polygon3D`` и ``Box3D``
хранят описание геометрии. Функция ``draw3d`` по этому описанию строит рисунок
средствами Matplotlib.

В исходном варианте ``FancyArrow3D`` рассчитан на ранние версии Matplotlib.
Начиная с Matplotlib 3.11 библиотека сама запрашивает у стрелки глубину для
сортировки объектов, а матрицу проекции больше нельзя брать из ``renderer.M``.
Поэтому в локальную копию добавлен ``do_3d_projection``: он получает матрицу у
осей и возвращает глубину. Публичный интерфейс и геометрический смысл примера
при этом не меняются.
"""

from math import sqrt, pi
import matplotlib
import os
from matplotlib.patches import Polygon, FancyArrowPatch
from matplotlib.collections import PatchCollection
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D, proj3d
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from colors import *

## https://stackoverflow.com/a/22867877/1704140
class FancyArrow3D(FancyArrowPatch):
    """Позволяет ``FancyArrowPatch`` изображать стрелку в трёхмерной сцене.

    Параметры:
        xs: Координаты x начала и конца стрелки.
        ys: Координаты y начала и конца стрелки.
        zs: Координаты z начала и конца стрелки.
        *args: Позиционные аргументы ``FancyArrowPatch``.
        **kwargs: Параметры стиля Matplotlib.
    """
    def __init__(self, xs, ys, zs, *args, **kwargs):
        FancyArrowPatch.__init__(self, (0,0), (0,0), *args, **kwargs)
        self._verts3d = xs, ys, zs

    def draw(self, renderer):
        """Проецирует начало и конец стрелки на плоскость перед рисованием.

        Параметры:
            renderer: Объект Matplotlib, выполняющий рисование.
        """
        # В Matplotlib 3.11 матрицы больше нет у ``renderer.M``.
        # Берём её у осей и по ней обновляем экранные координаты стрелки.
        self.do_3d_projection()
        FancyArrowPatch.draw(self, renderer)

    def do_3d_projection(self, renderer=None):
        """Возвращает глубину стрелки для сортировки в Matplotlib 3.11 и новее.

        Matplotlib вызывает этот метод перед тем, как упорядочить объекты по
        глубине. В первоначальном коде главы этого метода не было, а матрица
        преобразования бралась из ``renderer.M``. В современных версиях
        библиотеки этот путь больше не работает.

        Параметры:
            renderer: Объект Matplotlib. В текущей реализации он не нужен,
                но параметр сохранён для совместимости с вызовом библиотеки.

        Возвращаемое значение:
            Наименьшая проецированная z-координата; по ней Matplotlib
            упорядочивает объекты по глубине.
        """
        xs3d, ys3d, zs3d = self._verts3d
        xs, ys, zs = proj3d.proj_transform(xs3d, ys3d, zs3d, self.axes.get_proj())
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        return min(zs)


class Polygon3D():
    """Задаёт контур многоугольника в пространстве.

    ``draw3d`` соединяет каждую вершину со следующей и последнюю — с первой.
    Получается только контур: внутренняя область не закрашивается. Порядок
    вершин определяет порядок обхода границы.

    Параметры:
        *vertices: Вершины ``(x, y, z)`` в порядке обхода.
        color: Цвет рёбер Matplotlib.
    """
    def __init__(self, *vertices, color=blue):
        self.vertices = vertices
        self.color = color

class Points3D():
    """Задаёт несколько точек для одного пространственного рисунка.

    Каждая тройка ``(x, y, z)`` становится отдельной отметкой на осях
    ``x``, ``y`` и ``z``. Точки не соединяются между собой.

    Параметры:
        *vectors: Координаты точек ``(x, y, z)``.
        color: Цвет точек.
    """
    def __init__(self, *vectors, color=black):
        self.vectors = list(vectors)
        self.color = color

class Arrow3D():
    """Задаёт направленный отрезок в трёхмерном пространстве.

    ``tail`` — точка, из которой выходит стрелка, а ``tip`` — точка её
    окончания. Поэтому стрелка представляет вектор ``tip - tail``. Если
    ``tail`` не указан, стрелка начинается в начале координат ``(0, 0, 0)``.

    Параметры:
        tip: Координаты конца стрелки.
        tail: Координаты её начала; по умолчанию — начало координат.
        color: Цвет стрелки.
    """
    def __init__(self, tip, tail=(0,0,0), color=red):
        self.tip = tip
        self.tail = tail
        self.color = color

class Segment3D():
    """Задаёт отрезок между двумя точками в трёхмерном пространстве.

    В отличие от ``Arrow3D``, у отрезка нет направления и наконечника:
    ``draw3d`` проводит линию от ``start_point`` до ``end_point``.

    Параметры:
        start_point: Начало отрезка.
        end_point: Конец отрезка.
        color: Цвет линии.
        linestyle: Стиль линии Matplotlib.
    """
    def __init__(self, start_point, end_point, color=blue, linestyle='solid'):
        self.start_point = start_point
        self.end_point = end_point
        self.color = color
        self.linestyle = linestyle

class Box3D():
    """Задаёт пунктирный параллелепипед с рёбрами, параллельными осям.

    Объект принимает точку ``(x, y, z)``. Функция ``draw3d`` считает её
    вершиной, противоположной началу координат ``(0, 0, 0)``, и проводит
    пунктирные рёбра параллельно осям. Например, ``Box3D(2, 3, 4)`` строит
    параллелепипед, ограниченный плоскостями ``x = 0`` и ``x = 2``,
    ``y = 0`` и ``y = 3``, ``z = 0`` и ``z = 4``.

    Параметры:
        *vector: Три координаты вершины, противоположной ``(0, 0, 0)``.
    """
    def __init__(self, *vector):
        self.vector = vector

# Эта функция собирает координаты, по которым ``draw3d`` выбирает границы сцены.
def extract_vectors_3D(objects):
    """Поочерёдно извлекает точки, задающие пространственные примитивы.

    Функция не рисует объекты. ``draw3d`` использует выданные координаты,
    чтобы подобрать пределы всех трёх осей так, чтобы рисунок не обрезался.

    Параметры:
        objects: Объекты ``Polygon3D``, ``Points3D``, ``Arrow3D``,
            ``Segment3D`` или ``Box3D``. Для стрелки выдаются начало и
            конец, для отрезка — обе его точки.

    Порождает:
        Векторы, по которым ``draw3d`` определяет границы осей.

    Исключения:
        TypeError: Если передан неизвестный примитив.
    """
    for object in objects:
        if type(object) == Polygon3D:
            for v in object.vertices:
                yield v
        elif type(object) == Points3D:
            for v in object.vectors:
                yield v
        elif type(object) == Arrow3D:
            yield object.tip
            yield object.tail
        elif type(object) == Segment3D:
            yield object.start_point
            yield object.end_point
        elif type(object) == Box3D:
            yield object.vector
        else:
            raise TypeError("Неизвестный тип геометрического объекта: {}".format(object))

def draw3d(*objects, origin=True, axes=True, width=6, save_as=None, azim=None, elev=None, xlim=None, ylim=None, zlim=None, xticks=None, yticks=None, zticks=None,depthshade=False):
    """Строит пространственный рисунок из учебных геометрических объектов.

    Функция создаёт трёхмерные оси Matplotlib, определяет их границы по всем
    переданным координатам и рисует каждый объект в соответствии с его типом.
    ``Arrow3D`` становится стрелкой, ``Segment3D`` — линией, ``Points3D`` —
    набором отметок, а ``Box3D`` — вспомогательным пунктирным каркасом.

    Параметры:
        *objects: Примитивы ``Polygon3D``, ``Points3D``, ``Arrow3D``,
            ``Segment3D`` и ``Box3D``.
        origin: Показывать ли начало координат.
        axes: Показывать ли оси x, y и z.
        width: Ширина фигуры в дюймах.
        save_as: Необязательный путь сохранения изображения.
        azim: Азимут камеры Matplotlib.
        elev: Угол подъёма камеры Matplotlib.
        xlim: Необязательные границы x.
        ylim: Необязательные границы y.
        zlim: Необязательные границы z.
        xticks: Метки оси x.
        yticks: Метки оси y.
        zticks: Метки оси z.
        depthshade: Применять ли глубинное затенение точек.

    Возвращаемое значение:
        Ничего. Matplotlib показывает фигуру вызовом ``plt.show()``.
    """

    fig = plt.gcf()
    ax = fig.add_subplot(111, projection='3d')
    ax.view_init(elev=elev,azim=azim)
    
    all_vectors = list(extract_vectors_3D(objects))
    if origin:
        all_vectors.append((0,0,0))
    xs, ys, zs = zip(*all_vectors)

    max_x, min_x = max(0,*xs), min(0,*xs)
    max_y, min_y = max(0,*ys), min(0,*ys)
    max_z, min_z = max(0,*zs), min(0,*zs)

    x_size = max_x-min_x
    y_size = max_y-min_y
    z_size = max_z-min_z

    padding_x = 0.05 * x_size if x_size else 1
    padding_y = 0.05 * y_size if y_size else 1
    padding_z = 0.05 * z_size if z_size else 1

    plot_x_range = (min(min_x - padding_x,-2), max(max_x + padding_x,2))
    plot_y_range = (min(min_y - padding_y,-2), max(max_y + padding_y,2))
    plot_z_range = (min(min_z - padding_z,-2), max(max_z + padding_z,2))
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.set_zlabel('z')

    def draw_segment(start, end, color=black, linestyle='solid'):
        xs, ys, zs = [[start[i],end[i]] for i in range(0,3)]
        ax.plot(xs, ys, zs, color=color, linestyle=linestyle)

    if axes:
        draw_segment((plot_x_range[0],0,0), (plot_x_range[1],0,0))
        draw_segment((0,plot_y_range[0],0), (0,plot_y_range[1],0))
        draw_segment((0,0,plot_z_range[0]), (0,0,plot_z_range[1]))

    if origin:
        ax.scatter([0],[0],[0], color='k', marker='x')

    for object in objects:
        if type(object) == Points3D:
            xs, ys, zs = zip(*object.vectors)
            ax.scatter(xs,ys,zs,color=object.color,depthshade=depthshade)

        elif type(object) == Polygon3D:
            for i in range(0,len(object.vertices)):
                draw_segment(
                    object.vertices[i],
                    object.vertices[(i+1)%len(object.vertices)],
                    color=object.color)

        elif type(object) == Arrow3D:
            xs, ys, zs = zip(object.tail, object.tip)
            a = FancyArrow3D(xs,ys,zs, mutation_scale=20,arrowstyle='-|>', color=object.color)
            ax.add_artist(a)

        elif type(object) == Segment3D:
            draw_segment(object.start_point, object.end_point, color=object.color, linestyle=object.linestyle)

        elif type(object) == Box3D:
            x,y,z = object.vector
            kwargs = {'linestyle':'dashed', 'color':'gray'}
            draw_segment((0,y,0),(x,y,0),**kwargs)
            draw_segment((0,0,z),(0,y,z),**kwargs)
            draw_segment((0,0,z),(x,0,z),**kwargs)
            draw_segment((0,y,0),(0,y,z),**kwargs)
            draw_segment((x,0,0),(x,y,0),**kwargs)
            draw_segment((x,0,0),(x,0,z),**kwargs)
            draw_segment((0,y,z),(x,y,z),**kwargs)
            draw_segment((x,0,z),(x,y,z),**kwargs)
            draw_segment((x,y,0),(x,y,z),**kwargs)
        else:
            raise TypeError("Неизвестный тип геометрического объекта: {}".format(object))

    if xlim and ylim and zlim:
        plt.xlim(*xlim)
        plt.ylim(*ylim)
        ax.set_zlim(*zlim)
    if xticks and yticks and zticks:
        plt.xticks(xticks)
        plt.yticks(yticks)
        ax.set_zticks(zticks)
        
    if save_as:
        plt.savefig(save_as)

    plt.show()
