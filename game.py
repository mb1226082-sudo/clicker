from kivy.core.window import Window
from kivy.animation import Animation
from kivy.app import App
from kivy.lang import Builder
from kivy.properties import NumericProperty
from kivy.uix.button import Button
from kivy.uix.screenmanager import Screen, ScreenManager, WipeTransition


class MenuScreen(Screen):
    def go_game(self):
        self.manager.current = "game"


class Rock(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._base_size = None
        self._base_pos = None

    def _ensure_base(self):
        if self._base_size is None and self.width > 0 and self.height > 0:
            self._base_size = (self.width, self.height)
            self._base_pos = tuple(self.pos)

    def on_press(self):
        self._ensure_base()
        Animation.cancel_all(self)

        if self._base_size is not None:
            bw, bh = self._base_size
            bx, by = self.x, self.y
            nw, nh = bw * 0.9, bh * 0.9
            nx = bx + (bw - nw) / 2
            ny = by + (bh - nh) / 2

            anim = Animation(size=(nw, nh), pos=(nx, ny), duration=0.05) + Animation(
                size=(bw, bh), pos=(bx, by), duration=0.05
            )
            anim.start(self)

        parent = self.parent
        while parent is not None:
            if hasattr(parent, "handle_click"):
                parent.handle_click()
                break
            parent = parent.parent


class GameScreen(Screen):
    clicks = NumericProperty(0)
    click_power = NumericProperty(0)
    auto_cps = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.clicks = 0

    def go_menu(self):
        self.manager.current = "menu"

    def handle_click(self):
        self.clicks += 1


class Clicker(App):
    def build(self):
        Builder.load_file("clicker.kv")
        sm = ScreenManager(transition=WipeTransition(duration=1))
        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(GameScreen(name="game"))
        return sm


if __name__ == "__main__":
  Window.size = (360,780)
  app = Clicker()
  app.run()