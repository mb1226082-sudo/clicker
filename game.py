from kivy.config import Config

Config.set("input", "mouse", "mouse,disable_multitouch")
import math
import random

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse
from kivy.lang import Builder
from kivy.properties import NumericProperty
from kivy.uix.button import Button
from kivy.uix.screenmanager import Screen, ScreenManager, WipeTransition
from kivy.uix.widget import Widget


class MenuScreen(Screen):
    def go_game(self):
        self.manager.current = "game"


class ShopScreen(Screen):
    def go_game(self):
        self.manager.current = "game"

    def buy_power(self):
        app = App.get_running_app()
        game = self.manager.get_screen("game")
        if app.clicks >= app.power_cost:
            app.clicks -= app.power_cost
            app.click_power += 1
            app.power_level += 1
            app.power_cost = int(app.power_cost * 1.5)
            game.clicks = app.clicks
            game.click_power = app.click_power

    def buy_auto(self):
        app = App.get_running_app()
        game = self.manager.get_screen("game")
        if app.clicks >= app.auto_cost:
            app.clicks -= app.auto_cost
            app.auto_cps += 1
            app.auto_level += 1
            app.auto_cost = int(app.auto_cost * 1.6)
            game.clicks = app.clicks
            game.auto_cps = app.auto_cps


class Particle(Widget):
    def __init__(self, start_pos, color=(0.9, 0.85, 0.75, 1.0), size_px=12, **kwargs):
        super().__init__(size_hint=(None, None), size=(size_px, size_px), pos=start_pos, **kwargs)
        with self.canvas:
            self._color_instr = Color(*color)
            self._shape = Ellipse(pos=self.pos, size=self.size)

        self.bind(pos=self._update_shape, size=self._update_shape)

    def _update_shape(self, *args):
        self._shape.pos = self.pos
        self._shape.size = self.size


class Rock(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._base_size = None
        self._base_pos = None
        self._last_touch_pos = None

    def _ensure_base(self):
        if self._base_size is None and self.width > 0 and self.height > 0:
            self._base_size = (self.width, self.height)
            self._base_pos = tuple(self.pos)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos) and not self.disabled:
            self._last_touch_pos = tuple(touch.pos)
        return super().on_touch_down(touch)

    def _find_game_screen(self):
        parent = self.parent
        while parent is not None:
            if isinstance(parent, Screen):
                return parent
            parent = parent.parent
        return None

    def _spawn_particles(self, count=14):
        container = self._find_game_screen() or self.parent
        if container is None:
            return

        if self._last_touch_pos is not None:
            origin_x, origin_y = container.to_widget(*self._last_touch_pos)
            self._last_touch_pos = None
        else:
            origin_x, origin_y = container.to_widget(*self.center)

        palette = [
            (0.90, 0.85, 0.76, 1.0),
            (0.72, 0.67, 0.60, 1.0),
            (1.00, 0.90, 0.62, 1.0),
            (0.95, 0.72, 0.45, 1.0),
        ]

        for i in range(count):
            p_size = random.uniform(7, 15)
            base_angle = (2 * math.pi / count) * i
            angle = base_angle + random.uniform(-0.25, 0.25)
            dist = random.uniform(55, 140)
            duration = random.uniform(0.28, 0.50)

            start_x = origin_x - p_size / 2
            start_y = origin_y - p_size / 2
            end_x = start_x + math.cos(angle) * dist
            end_y = start_y + math.sin(angle) * dist - random.uniform(8, 28)

            particle = Particle(
                start_pos=(start_x, start_y),
                color=random.choice(palette),
                size_px=p_size,
            )
            container.add_widget(particle)

            def _remove_particle(anim, widget, p_container=container):
                Clock.schedule_once(lambda dt: p_container.remove_widget(widget), 0)

            anim = Animation(
                pos=(end_x, end_y),
                size=(p_size * 0.2, p_size * 0.2),
                opacity=0.0,
                duration=duration,
                t="out_quad",
            )
            anim.bind(on_complete=_remove_particle)
            anim.start(particle)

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

        self._spawn_particles(count=14)

        parent = self.parent
        while parent is not None:
            if hasattr(parent, "handle_click"):
                parent.handle_click()
                break
            parent = parent.parent


class GameScreen(Screen):
    clicks = NumericProperty(0)
    click_power = NumericProperty(1)
    auto_cps = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_interval(self._auto_tick, 1.0)

    def _auto_tick(self, dt):
        app = App.get_running_app()
        if app and app.auto_cps > 0:
            app.clicks += app.auto_cps
            self.clicks = app.clicks

    def go_menu(self):
        self.manager.current = "menu"

    def go_shop(self):
        app = App.get_running_app()
        if app:
            self.clicks = app.clicks
            self.click_power = app.click_power
            self.auto_cps = app.auto_cps
        self.manager.current = "shop"

    def handle_click(self):
        app = App.get_running_app()
        if app:
            app.clicks += app.click_power
            self.clicks = app.clicks


class Clicker(App):
    clicks = NumericProperty(0)
    click_power = NumericProperty(1)
    power_level = NumericProperty(1)
    power_cost = NumericProperty(15)
    auto_cps = NumericProperty(0)
    auto_level = NumericProperty(0)
    auto_cost = NumericProperty(30)

    def build(self):
        Builder.load_file("clicker.kv")
        sm = ScreenManager(transition=WipeTransition(duration=0.4))
        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(GameScreen(name="game"))
        sm.add_widget(ShopScreen(name="shop"))
        return sm


if __name__ == "__main__":
    Clicker().run()