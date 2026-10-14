"""Flowchart с дорожками (swimlanes) для кухни фастфуда, вариант 20.
Запуск: python make_flowchart.py  ->  flowchart_swimlanes.png"""
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

LANES = ["Источник\n(И1, И2, И3)", "Диспетчер\nпостановки", "Тикет-лента\n(буфер)",
         "Диспетчер\nвыбора", "Повара"]
DX, DY = 4.4, 2.0          # шаг по дорожкам и по строкам
HW, HH = 1.85, 0.62         # полуразмеры блока
DW, DH = 1.75, 0.95         # полуразмеры ромба
X = lambda lane: lane * DX
Y = lambda row: -row * DY

fig, ax = plt.subplots(figsize=(21, 31))
ax.set_xlim(-2.4, DX * 4 + 2.4)
ax.set_ylim(Y(14.8) - 0.2, 1.9)
ax.axis("off")

# дорожки
for i, name in enumerate(LANES):
    ax.add_patch(Rectangle((X(i) - DX / 2, Y(14.8)), DX, 0.75 - Y(14.8),
                           fc="#f6f6fb" if i % 2 == 0 else "#ffffff", ec="#888", lw=1.4, zorder=0))
    ax.text(X(i), 1.25, name, ha="center", va="center", fontsize=17, fontweight="bold")

def wrap(t, w=24):
    return "\n".join(textwrap.wrap(t, w))

def box(lane, row, text, kind="step"):
    x, y = X(lane), Y(row)
    if kind == "step":
        ax.add_patch(FancyBboxPatch((x - HW, y - HH), 2 * HW, 2 * HH, boxstyle="round,pad=0.02",
                                    fc="#e8f1ff", ec="#2b5aa8", lw=2, zorder=2))
    elif kind == "term":
        ax.add_patch(FancyBboxPatch((x - HW, y - HH), 2 * HW, 2 * HH, boxstyle="round,pad=0.02,rounding_size=0.55",
                                    fc="#e6f7e6", ec="#2e7d32", lw=2, zorder=2))
    elif kind == "dec":
        ax.add_patch(Polygon([(x, y + DH), (x + DW, y), (x, y - DH), (x - DW, y)],
                             fc="#fff4d6", ec="#b8860b", lw=2, zorder=2))
    elif kind == "rej":
        ax.add_patch(FancyBboxPatch((x - HW, y - HH), 2 * HW, 2 * HH, boxstyle="round,pad=0.02",
                                    fc="#ffe3e3", ec="#c62828", lw=2, zorder=2))
    ax.text(x, y, wrap(text, 17 if kind == "dec" else 21), ha="center", va="center",
            fontsize=12.5, zorder=3)

def top(l, r, d=False):    return (X(l), Y(r) + (DH if d else HH))
def bot(l, r, d=False):    return (X(l), Y(r) - (DH if d else HH))
def left(l, r, d=False):   return (X(l) - (DW if d else HW), Y(r))
def right(l, r, d=False):  return (X(l) + (DW if d else HW), Y(r))

def arrow(pts, label=None, lpos=None, color="#222"):
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=2, zorder=1)
    a, b = pts[-2], pts[-1]
    if len(pts) == 2:
        pass
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=color, lw=2,
                                                    shrinkA=0, shrinkB=0), zorder=1)
    if label:
        lx, ly = lpos if lpos else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        ax.text(lx, ly, label, fontsize=13, fontweight="bold", ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=1.5), zorder=4)

# ---- узлы ----
box(0, 0, "Старт: таймер ИЗ2, интервал U(a, b)", "term")
box(0, 1, "Создать заказ (номер, канал, состав, время)")
box(1, 2, "Принять заказ, учесть поступление")
box(2, 3, "Лента заполнена?", "dec")
box(1, 4, "Д1ОО4: вытеснить заказ, поставленный последним", "rej")
box(1, 5, "Учесть отказ, вытесненный заказ уходит из системы", "rej")
box(2, 6, "Д1ОЗ2: поставить заказ на первое свободное место")
box(3, 7, "Есть свободный повар?", "dec")
box(3, 8, "Ждать события: повар освободился", "term")
box(3, 9, "Д2Б1: взять первый заказ (FIFO), сдвинуть ленту")
box(3, 10, "Д2П2: найти свободного повара по кольцу, указатель = k + 1")
box(4, 11, "Начать приготовление, время ПЗ1: Exp(mu)")
box(4, 12, "Заказ готов, повар свободен, заказ уходит, учесть статистику")
box(3, 13, "Лента не пуста?", "dec")
box(3, 14, "Ждать следующего заказа или события", "term")

# ---- стрелки ----
arrow([bot(0, 0), top(0, 1)])
arrow([right(0, 1), (X(1), Y(1)), top(1, 2)])
arrow([right(1, 2), (X(2), Y(2)), top(2, 3, True)])
arrow([left(2, 3, True), (X(1), Y(3)), top(1, 4)], "Да", (X(1) + 1.2, Y(3) + 0.3))
arrow([bot(1, 4), top(1, 5)])
arrow([right(1, 5), (X(2), Y(5)), top(2, 6)])
arrow([bot(2, 3, True), top(2, 6)], "Нет", (X(2) + 0.45, Y(3) - 1.3))
arrow([right(2, 6), (X(3), Y(6)), top(3, 7, True)])
ax.text(X(2) + 2.7, Y(6) + 0.42, "триггер:\nзаказ поставлен", fontsize=12, style="italic", color="#444", ha="center", va="center")
arrow([bot(3, 7, True), top(3, 8)], "Нет", (X(3) + 0.45, Y(7) - 1.3))
xr = X(3) + 1.98
arrow([right(3, 7, True), (xr, Y(7)), (xr, Y(9)), right(3, 9)], "Да", (xr + 0.0, Y(8) + 0.55))
arrow([bot(3, 9), top(3, 10)])
arrow([right(3, 10), (X(4), Y(10)), top(4, 11)])
arrow([bot(4, 11), top(4, 12)])
arrow([left(4, 12), (X(3), Y(12)), top(3, 13, True)])
ax.text(X(3) + 1.25, Y(12) + 0.5, "триггер:\nповар освободился", fontsize=12, style="italic", color="#444", ha="center", va="center")
xl = X(3) - 1.98
arrow([left(3, 13, True), (xl, Y(13)), (xl, Y(9)), left(3, 9)], "Да", (xl, Y(11) + 0.2))
arrow([bot(3, 13, True), top(3, 14)], "Нет", (X(3) + 0.45, Y(13) - 1.3))

fig.savefig("flowchart_swimlanes.png", dpi=90, bbox_inches="tight", facecolor="white")
print("ok")
