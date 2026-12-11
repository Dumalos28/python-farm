import kivy
kivy.require('2.0.0')

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.utils import platform

from engine import FarmEngine, save_code, load_code, save_game, load_game
from editor import CodeEditor

# --- Color Palette (Game Style) ---
COLORS = {
    'bg_dark': (0.06, 0.08, 0.1, 1),
    'panel_bg': (0.1, 0.12, 0.15, 1),
    'grass_dark': (0.15, 0.22, 0.15, 1),
    'grass_light': (0.2, 0.3, 0.2, 1),
    'hay_ready': (0.35, 0.65, 0.25, 1),
    'hay_growing': (0.25, 0.5, 0.2, 1),
    'dirt': (0.35, 0.25, 0.15, 1),
    'drone': (1, 0.85, 0.15, 1),
    'drone_shadow': (0, 0, 0, 0.3),
    'text_main': (0.95, 0.95, 0.9, 1),
    'text_dim': (0.6, 0.65, 0.6, 1),
    'accent_green': (0.3, 0.7, 0.3, 1),
    'accent_blue': (0.2, 0.5, 0.8, 1),
    'accent_orange': (0.9, 0.5, 0.15, 1),
    'accent_red': (0.85, 0.25, 0.2, 1),
    'gold': (1, 0.8, 0.1, 1),
    'border': (0.2, 0.25, 0.3, 1),
}

class FarmCell(Label):
    def __init__(self, x, y, **kwargs):
        super().__init__(**kwargs)
        self.grid_x = x
        self.grid_y = y
        self.hay_stage = 1  # 0=dirt, 1=ready, 2=growing
        self.has_drone = False
        self.size_hint = (None, None)
        self.size = (dp(44), dp(44))
        self.halign = 'center'
        self.valign = 'middle'
        self.font_size = dp(20)
        self.bold = True
        self.color = COLORS['text_main']
        self.bind(pos=self.draw_bg, size=self.draw_bg)
        self.draw_bg()

    def draw_bg(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            # Base tile
            if (self.grid_x + self.grid_y) % 2 == 0:
                Color(*COLORS['grass_dark'])
            else:
                Color(*COLORS['grass_light'])
            Rectangle(pos=self.pos, size=self.size)
            
            # Crop overlay
            if self.hay_stage == 1:  # Ready
                Color(*COLORS['hay_ready'])
                # Draw crop shape
                cx, cy = self.center_x, self.center_y
                w, h = self.width * 0.6, self.height * 0.7
                # Simple grass blades
                for i in range(-2, 3):
                    Line(points=[cx + i*dp(3), cy - h/2, cx + i*dp(3) + dp(2), cy + h/2], width=dp(1.5))
            elif self.hay_stage == 2:  # Growing
                Color(*COLORS['hay_growing'])
                cx, cy = self.center_x, self.center_y
                for i in range(-1, 2):
                    Line(points=[cx + i*dp(4), cy, cx + i*dp(4), cy + dp(10)], width=dp(2))
            elif self.hay_stage == 0:  # Dirt
                Color(*COLORS['dirt'])
                Rectangle(pos=self.pos, size=self.size)
            
            # Drone
            if self.has_drone:
                Color(*COLORS['drone_shadow'])
                Ellipse(pos=(self.center_x - dp(14), self.center_y - dp(10)), size=(dp(28), dp(12)))
                Color(*COLORS['drone'])
                Ellipse(pos=(self.center_x - dp(16), self.center_y - dp(4)), size=(dp(32), dp(18)))
                # Rotor
                Color(1, 1, 1, 0.6)
                Line(circle=(self.center_x, self.center_y + dp(8), dp(10)), width=dp(1.5))
                # Body detail
                Color(0.8, 0.6, 0.05, 1)
                Rectangle(pos=(self.center_x - dp(6), self.center_y + dp(2)), size=(dp(12), dp(6)))

    def update_state(self, hay_stage, has_drone):
        self.hay_stage = hay_stage
        self.has_drone = has_drone
        self.draw_bg()


class FarmView(GridLayout):
    def __init__(self, engine, **kwargs):
        super().__init__(cols=engine.size, rows=engine.size, spacing=dp(2), padding=dp(5), **kwargs)
        self.engine = engine
        self.cells = []
        self.build_grid()
        self.update_view()

    def build_grid(self):
        # Kivy adds bottom-up, but we want (0,0) at bottom-left visually
        # So we create rows from top to bottom (y=size-1 down to 0)
        for y in range(self.engine.size - 1, -1, -1):
            row = []
            for x in range(self.engine.size):
                cell = FarmCell(x, y)
                self.add_widget(cell)
                row.append(cell)
            self.cells.append(row)
        # self.cells[0] is now top row (y=size-1), self.cells[-1] is bottom (y=0)

    def update_view(self):
        for display_row_idx, y in enumerate(range(self.engine.size - 1, -1, -1)):
            for x in range(self.engine.size):
                cell = self.cells[display_row_idx][x]
                hay_val = self.engine.grid[x][y]
                # 1=ready, 0=empty/dirt, we could add growing state later
                stage = 1 if hay_val == 1 else 0
                has_drone = (x, y) == self.engine.get_pos()
                cell.update_state(stage, has_drone)


class ConsoleView(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', size_hint_y=0.28, padding=dp(5), spacing=dp(3), **kwargs)
        with self.canvas.before:
            Color(*COLORS['panel_bg'])
            self.bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_bg, size=self.update_bg)

        # Inventory Bar
        inv_bar = BoxLayout(size_hint_y=None, height=dp(35), spacing=dp(10), padding=dp(5))
        with inv_bar.canvas.before:
            Color(0.08, 0.1, 0.12, 1)
            self.inv_bg = Rectangle(pos=inv_bar.pos, size=inv_bar.size)
        inv_bar.bind(pos=lambda i,v: setattr(self.inv_bg, 'pos', i.pos), 
                     size=lambda i,v: setattr(self.inv_bg, 'size', i.size))
        
        self.inv_labels = {}
        for key, icon, color in [
            ('hay', '🌾', COLORS['gold']),
            ('seeds', '🌱', COLORS['accent_green']),
            ('water', '💧', COLORS['accent_blue']),
            ('money', '💰', COLORS['gold']),
            ('energy', '⚡', COLORS['accent_orange']),
            ('day', '📅', COLORS['text_dim']),
        ]:
            lbl = Label(text=f"{icon} 0", font_size=dp(13), color=color, bold=True, 
                        size_hint_x=None, width=dp(80), halign='left', valign='middle')
            lbl.bind(size=lambda l,v: setattr(l, 'text_size', l.size))
            self.inv_labels[key] = lbl
            inv_bar.add_widget(lbl)
        self.add_widget(inv_bar)

        # Log Area
        self.log_label = Label(
            text="[b]>> SYSTEM ONLINE[/b]\n[b]>> Welcome to Python Farm[/b]\n>> Tap keys to code. Press RUN.",
            size_hint_y=None,
            height=dp(140),
            halign='left',
            valign='top',
            text_size=(dp(400), None),
            color=COLORS['text_main'],
            font_size=dp(11),
            markup=True
        )
        self.log_label.bind(texture_size=self.on_texture_size)
        
        scroll = ScrollView(do_scroll_x=False)
        scroll.add_widget(self.log_label)
        self.add_widget(scroll)

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size

    def on_texture_size(self, instance, value):
        instance.height = max(dp(140), value[1] + dp(10))
        instance.text_size = (instance.width, None)

    def add_log(self, msg, color=None):
        c = color or COLORS['text_main']
        self.log_label.text += f"\n[color={self.rgb_to_hex(c)}]>> {msg}[/color]"
        lines = self.log_label.text.split('\n')
        if len(lines) > 30:
            self.log_label.text = '\n'.join(lines[-30:])

    def rgb_to_hex(self, rgb):
        return '{:02x}{:02x}{:02x}'.format(int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))

    def update_inventory(self, inv, energy, day, money):
        self.inv_labels['hay'].text = f"🌾 {inv.get('hay', 0)}"
        self.inv_labels['seeds'].text = f"🌱 {inv.get('seeds', 0)}"
        self.inv_labels['water'].text = f"💧 {inv.get('water', 0)}"
        self.inv_labels['money'].text = f"💰 ${money}"
        self.inv_labels['energy'].text = f"⚡ {energy}"
        self.inv_labels['day'].text = f"📅 Day {day}"


class TutorialPopup(Popup):
    def __init__(self, **kwargs):
        super().__init__(title="📖 TUTORIAL", size_hint=(0.9, 0.9), **kwargs)
        content = ScrollView()
        layout = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(15), spacing=dp(10))
        layout.bind(minimum_height=layout.setter('height'))
        
        lessons = [
            ("1. BASICS", "Write Python code in the editor. Use the keyboard buttons for quick input.\n\n"
             "Press [b]RUN[/b] to execute your code.\n\n"
             "The drone (🚁) starts at bottom-left (0,0)."),
            ("2. MOVEMENT", "[b]move(direction)[/b] - Moves drone one tile.\n"
             "Directions: [b]north[/b], [b]south[/b], [b]east[/b], [b]west[/b]\n\n"
             "Example:\n[code]move(east)\nmove(north)[/code]\n\n"
             "Costs 1 Energy per move."),
            ("3. HARVEST & PLANT", "[b]harvest()[/b] - Collects hay from current tile (green tiles).\n"
             "Gives 1 Hay. Costs 2 Energy.\n\n"
             "[b]plant()[/b] - Plants a seed on empty tile (brown).\n"
             "Costs 1 Seed + 1 Energy.\n\n"
             "[b]water()[/b] - Instantly grows crop. Costs 1 Water + 1 Energy."),
            ("4. LOOPS & LOGIC", "Automate with Python!\n\n"
             "[code]for _ in range(5):\n    harvest()\n    move(east)[/code]\n\n"
             "[code]while can_harvest():\n    harvest()\n    move(east)[/code]\n\n"
             "Use [b]if[/b], [b]else[/b], [b]for[/b], [b]while[/b]."),
            ("5. SHOP & DAYS", "[b]sell_hay(amount)[/b] - Sell hay for $5 each.\n"
             "[b]buy_seeds(amount)[/b] - $3 each.\n"
             "[b]buy_water(amount)[/b] - $2 each.\n\n"
             "[b]next_day()[/b] - Restores Energy to 100,\n"
             "crops regrow randomly (30% chance).\n"
             "Day counter increases."),
            ("6. TIPS", "• [b]Tab↓[/b] key triggers autocomplete!\n"
             "• Code auto-saves on RUN.\n"
             "• Use SAVE/LOAD buttons for slots.\n"
             "• Console shows errors in red.\n"
             "• Energy management is key!\n"
             "• Plan routes to minimize moves.")
        ]
        
        for title, body in lessons:
            card = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(10), spacing=dp(5))
            card.bind(minimum_height=card.setter('height'))
            with card.canvas.before:
                Color(0.12, 0.15, 0.18, 1)
                Rectangle(pos=card.pos, size=card.size)
            card.bind(pos=lambda c,v: c.canvas.before.children[-1].pos.__setattr__('pos', c.pos),
                      size=lambda c,v: c.canvas.before.children[-1].size.__setattr__('size', c.size))
            
            lbl_title = Label(text=title, font_size=dp(16), bold=True, color=COLORS['gold'],
                              size_hint_y=None, height=dp(30), halign='left')
            lbl_title.bind(size=lambda l,v: setattr(l, 'text_size', l.size))
            card.add_widget(lbl_title)
            
            lbl_body = Label(text=body, font_size=dp(12), color=COLORS['text_main'],
                             size_hint_y=None, halign='left', valign='top', markup=True)
            lbl_body.bind(texture_size=lambda l,v: setattr(l, 'height', v[1]))
            lbl_body.bind(width=lambda l,v: setattr(l, 'text_size', (v, None)))
            card.add_widget(lbl_body)
            
            layout.add_widget(card)
        
        content.add_widget(layout)
        self.content = content


class MainLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='horizontal', **kwargs)
        with self.canvas.before:
            Color(*COLORS['bg_dark'])
            self.bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=lambda w,v: setattr(self.bg, 'pos', w.pos),
                  size=lambda w,v: setattr(self.bg, 'size', w.size))

        # Engine
        self.engine = FarmEngine(size=10)
        load_game(self.engine)  # Auto-load game state

        # Left Panel: Farm + Console
        left = BoxLayout(orientation='vertical', size_hint_x=0.52, spacing=dp(3), padding=dp(5))
        
        # Top bar
        top_bar = BoxLayout(size_hint_y=None, height=dp(45), spacing=dp(5))
        for txt, cb, clr in [
            ("📖 TUTORIAL", self.show_tutorial, COLORS['accent_blue']),
            ("💾 SAVE GAME", self.save_game_state, COLORS['accent_green']),
            ("🔄 NEW DAY", self.next_day, COLORS['accent_orange']),
            ("⚙️ RESET", self.reset_game, COLORS['accent_red']),
        ]:
            btn = Button(text=txt, font_size=dp(11), background_color=clr, bold=True)
            btn.bind(on_press=cb)
            top_bar.add_widget(btn)
        left.add_widget(top_bar)

        self.farm_view = FarmView(self.engine, size_hint_y=0.65)
        left.add_widget(self.farm_view)

        self.console = ConsoleView()
        left.add_widget(self.console)

        self.add_widget(left)

        # Right Panel: Editor
        self.editor = CodeEditor(
            on_run_callback=self.run_user_code,
            on_save_callback=save_code,
            on_load_callback=load_code,
            size_hint_x=0.48
        )
        self.add_widget(self.editor)

        # Initial refresh
        Clock.schedule_once(lambda dt: self.refresh_ui(), 0.5)

    def show_tutorial(self, instance):
        TutorialPopup().open()

    def save_game_state(self, instance):
        if save_game(self.engine):
            self.console.add_log("Game saved!", COLORS['accent_green'])
        else:
            self.console.add_log("Save failed!", COLORS['accent_red'])

    def next_day(self, instance):
        self.engine.next_day()
        self.refresh_ui()
        self.console.add_log(f"Day {self.engine.day} begun!", COLORS['gold'])

    def reset_game(self, instance):
        self.engine = FarmEngine(size=10)
        self.farm_view.engine = self.engine
        self.farm_view.cells = []
        self.farm_view.clear_widgets()
        self.farm_view.build_grid()
        self.refresh_ui()
        self.console.add_log("Game reset!", COLORS['accent_orange'])

    def run_user_code(self, code_text):
        # Auto-save code on run
        save_code(code_text)
        
        self.console.add_log("--- EXECUTING ---", COLORS['accent_blue'])
        
        # API Functions
        def move(dir): 
            ok = self.engine.move(dir)
            self.refresh_ui()
            return ok
        def harvest(): 
            self.engine.harvest()
            self.refresh_ui()
        def plant(): 
            self.engine.plant()
            self.refresh_ui()
        def water(): 
            self.engine.water()
            self.refresh_ui()
        def sell_hay(amount=1): 
            self.engine.sell_hay(amount)
            self.refresh_ui()
        def buy_seeds(amount=1): 
            self.engine.buy_seeds(amount)
            self.refresh_ui()
        def buy_water(amount=1): 
            self.engine.buy_water(amount)
            self.refresh_ui()
        def next_day(): 
            self.engine.next_day()
            self.refresh_ui()
        def can_harvest(): 
            return self.engine.can_harvest()
        def get_pos(): 
            return self.engine.get_pos()
        def game_print(*args, **kwargs):
            msg = " ".join(map(str, args))
            self.console.add_log(msg)
        
        user_globals = {
            'move': move, 'harvest': harvest, 'plant': plant, 'water': water,
            'sell_hay': sell_hay, 'buy_seeds': buy_seeds, 'buy_water': buy_water,
            'next_day': next_day, 'can_harvest': can_harvest, 'get_pos': get_pos,
            'print': game_print,
            'north': 'north', 'south': 'south', 'east': 'east', 'west': 'west',
            'True': True, 'False': False, 'None': None,
            'range': range, 'len': len, 'int': int, 'str': str,
            '__name__': '__main__'
        }

        try:
            exec(code_text, user_globals)
            self.console.add_log("--- DONE ---", COLORS['accent_green'])
        except Exception as e:
            self.console.add_log(f"[ERROR] {type(e).__name__}: {e}", COLORS['accent_red'])
        
        self.refresh_ui()

    def refresh_ui(self):
        self.farm_view.update_view()
        self.console.update_inventory(
            self.engine.inventory, 
            self.engine.energy, 
            self.engine.day, 
            self.engine.money
        )


class FarmingPythonApp(App):
    def build(self):
        self.title = "Python Farm: Code & Harvest"
        # Force landscape on mobile
        if platform == 'android':
            from kivy.core.window import Window
            Window.orientation = 'landscape'
        return MainLayout()

    def on_pause(self):
        # Save on pause (Android background)
        save_game(self.root.engine)
        save_code(self.root.editor.code_input.text)
        return True

    def on_resume(self):
        # Refresh UI on resume
        self.root.refresh_ui()

if __name__ == '__main__':
    FarmingPythonApp().run()