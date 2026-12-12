from kivy.app import App
from kivy.uix.button import Button 
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen,ScreenManager,WipeTransition
from kivy.animation import Animation
class Clicker(App):
    def build(self):
        sm = ScreenManager(transition=WipeTransition(duration=1))
        sm.add_widget(MenuScreen(name = "menu"))
        sm.add_widget(GameScreen(name="game"))
       
        return sm
    
class MenuScreen(Screen):
    def go_game(self):
            
        self.manager.current = "game"

class Rock(Button):
    def on_press(self):
        print(self.parent.parent)
        self.parent.parent.handle_clicks()


class GameScreen(Screen):
     def go_menu(self):
    
            self.manager.current = "menu"
     def __init__(self,**kwargs):
         super().__init__(**kwargs)
         self.clicks = 0

         
     def handle_click(self):
        self.clicks +=1
        print(self.clicks)
        
app = Clicker()
app.run()