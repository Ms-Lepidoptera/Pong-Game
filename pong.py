import sys
import random

from PySide6.QtWidgets import QWidget, QApplication
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import Qt, QTimer


# =========================
# MODEL
# =========================
# TODO: Füge hier die drei Klassen BallModel, PaddleModel, GameModel ein

class BallModel:
    def __init__(self):
        self.x = 200
        self.y = 100
        self.dx = -3
        self.dy = 3
        self.size = 12

    def move(self):
        self.x += self.dx
        self.y += self.dy

    def reset(self, width, height):
        self.x = width/2
        self.y = height/2

    def bounce_x(self):
        self.dx *= -1

    def bounce_y(self):
        self.dy *= -1

class PaddleModel:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.paddle_width = 100
        self.paddle_height = 15
        self.speed = 20

    def reset(self, width):
        self.x = width/2
        
    def move_left(self):
        self.x -= self.speed
        if self.x <0 :
            self.x = 0 

    def move_right(self, max_width):
        self.x += self.speed
        if self.x > max_width - self.paddle_width:
            self.x = max_width - self.paddle_width


    def get_rect(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.paddle_width, self.paddle_height)

class GameModel:
    def __init__(self, width, height):
        self.height = height
        self.width = width
        self.ball = BallModel()
        self.paddle = PaddleModel(self.width/2, 350)
        self.running = False

    def start(self):
        self.running = True

    def reset(self, width, height):
        self.ball.reset(width, height)
        self.paddle.reset(width)


    def check_paddle_collision(self):
        px, py, pw, ph = self.paddle.get_rect()
        b = self.ball
        if px <= b.x + b.size <= px + pw and b.y + b.size >= py:
            b.bounce_y()

    def check_wall_collision(self):
        b = self.ball
        if b.x <= 0 or b.x + b.size >= self.width:
            b.bounce_x()
        if b.y <= 0:
            b.bounce_y()

    def is_game_over(self):
        b = self.ball
        if b.y > self.height:
            return True

    def update(self):
        if not self.running:
            return
        self.ball.move()
        self.check_paddle_collision()
        self.check_wall_collision()
        if self.is_game_over():
            self.reset(self.width, self.height)




# HINWEIS:
# Damit View angezegit wird: pip install PySide6 ausführen
# Variablen/Methoden müssen genau wie in der Aufgabenstellung heißen, damit es keine Fehler gibt

# ========================
# VIEW
# =========================

class GameView(QWidget):

    def __init__(self, model):
        super().__init__()
        self.model = model

        self.setFixedSize(model.width, model.height)

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.fillRect(self.rect(), QColor(20, 20, 20))

        # Paddle
        px, py, pw, ph = self.model.paddle.get_rect()
        painter.fillRect(px, py, pw, ph, QColor(200, 200, 200))

        # Ball
        b = self.model.ball
        painter.setBrush(QColor(255, 255, 255))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(b.x, b.y, b.size, b.size)

        # Start Text
        if not self.model.running:
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(self.rect(), Qt.AlignCenter, "Press ENTER to start")


# =========================
# CONTROLLER
# =========================

class GameController:

    def __init__(self, model, view):
        self.model = model
        self.view = view

        self.timer = QTimer()
        self.timer.timeout.connect(self.game_loop)
        self.timer.start(16)

        self.view.setFocusPolicy(Qt.StrongFocus)
        self.view.keyPressEvent = self.key_press

    def game_loop(self):
        self.model.update()
        self.view.update()

    def key_press(self, event):

        if event.key() == Qt.Key_Left:
            self.model.paddle.move_left()

        elif event.key() == Qt.Key_Right:
            self.model.paddle.move_right(self.model.width)

        elif event.key() == Qt.Key_Return:
            self.model.start()


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    WIDTH = 600
    HEIGHT = 400

    model = GameModel(WIDTH, HEIGHT)
    view = GameView(model)
    controller = GameController(model, view)

    view.show()

    sys.exit(app.exec())
