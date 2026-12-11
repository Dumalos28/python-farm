from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.metrics import dp
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard

# --- Autocomplete Data ---
AUTOCOMPLETE_KEYWORDS = [
    "def", "if", "else", "elif", "for", "while", "in", "range", "return",
    "True", "False", "None", "and", "or", "not", "import", "from", "as",
    "try", "except", "finally", "raise", "with", "lambda", "yield",
    # Game API
    "move", "harvest", "plant", "water", "sell_hay", "buy_seeds", "buy_water",
    "next_day", "can_harvest", "get_pos", "print",
    # Directions
    "north", "south", "east", "west"
]

class CodeEditor(BoxLayout):
    def __init__(self, on_run_callback, on_save_callback, on_load_callback, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.on_run_callback = on_run_callback
        self.on_save_callback = on_save_callback
        self.on_load_callback = on_load_callback
        self.suggestion_popup = None
        self.suggestion_list = []

        # --- Toolbar ---
        toolbar = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5), padding=dp(5))
        for txt, cb in [
            ("SAVE", self.save_code),
            ("LOAD", self.load_code),
            ("CLEAR", self.clear_code),
            ("PASTE", self.paste_code),
            ("RUN", lambda x: on_run_callback(self.code_input.text)),
        ]:
            btn = Button(text=txt, font_size=dp(12), background_color=(0.2, 0.4, 0.6, 1))
            btn.bind(on_press=cb)
            toolbar.add_widget(btn)
        self.add_widget(toolbar)

        # --- Code Input Area ---
        self.code_input = TextInput(
            text="def main():\n    harvest()\n    \nmain()",
            font_size=dp(15),
            size_hint_y=0.6,
            background_color=(0.08, 0.08, 0.12, 1),
            foreground_color=(0.9, 0.9, 0.95, 1),
            cursor_color=(1, 0.8, 0.2, 1),
            hint_text="Write your Python code here...",
            multiline=True,
            use_bubble=True,
            write_tab=False  # We handle Tab ourselves
        )
        self.code_input.bind(on_text_validate=self.on_enter_key)
        self.code_input.bind(cursor=self.on_cursor_move)
        self.add_widget(self.code_input)

        # --- Custom Keyboard ---
        self.keyboard = CustomKeyboard(target_input=self.code_input, editor=self)
        self.add_widget(self.keyboard)

    def on_enter_key(self, instance):
        # Auto-indent on Enter
        cursor = instance.cursor_index()
        text = instance.text[:cursor]
        lines = text.split('\n')
        last_line = lines[-1]
        indent = len(last_line) - len(last_line.lstrip())
        if last_line.rstrip().endswith(':'):
            indent += 4
        instance.insert_text('\n' + ' ' * indent)

    def on_cursor_move(self, instance, value):
        # Trigger autocomplete on Tab or after typing
        pass

    def show_autocomplete(self, prefix):
        matches = [kw for kw in AUTOCOMPLETE_KEYWORDS if kw.startswith(prefix)]
        if not matches:
            self.hide_autocomplete()
            return
        
        self.suggestion_list = matches
        content = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(200))
        scroll = ScrollView()
        grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(2))
        grid.bind(minimum_height=grid.setter('height'))
        
        for kw in matches:
            btn = Button(text=kw, size_hint_y=None, height=dp(30), font_size=dp(14),
                         background_color=(0.15, 0.2, 0.3, 1), halign='left')
            btn.bind(on_press=lambda b, k=kw: self.apply_autocomplete(k))
            grid.add_widget(btn)
        
        scroll.add_widget(grid)
        content.add_widget(scroll)
        
        self.suggestion_popup = Popup(title="Suggestions", content=content, 
                                      size_hint=(0.4, 0.3), pos_hint={'right': 1, 'top': 0.4},
                                      auto_dismiss=True)
        self.suggestion_popup.open()

    def apply_autocomplete(self, keyword):
        ti = self.code_input
        cursor = ti.cursor_index()
        # Find start of current word
        text_before = ti.text[:cursor]
        import re
        match = re.search(r'([a-zA-Z_][a-zA-Z0-9_]*)$', text_before)
        if match:
            start = cursor - len(match.group(1))
            ti.text = ti.text[:start] + keyword + ti.text[cursor:]
            ti.cursor_index = start + len(keyword)
        self.hide_autocomplete()

    def hide_autocomplete(self):
        if self.suggestion_popup:
            self.suggestion_popup.dismiss()
            self.suggestion_popup = None

    def save_code(self, instance):
        if self.on_save_callback(self.code_input.text):
            self.show_toast("Code saved!")
        else:
            self.show_toast("Save failed!")

    def load_code(self, instance):
        code = self.on_load_callback()
        self.code_input.text = code
        self.show_toast("Code loaded!")

    def clear_code(self, instance):
        self.code_input.text = ""
        self.show_toast("Cleared!")

    def paste_code(self, instance):
        try:
            text = Clipboard.paste()
            self.code_input.insert_text(text)
        except:
            pass

    def show_toast(self, msg):
        # Simple popup toast
        pop = Popup(title="", content=Label(text=msg, font_size=dp(16)), 
                    size_hint=(0.4, 0.15), auto_dismiss=True)
        pop.open()
        Clock.schedule_once(lambda dt: pop.dismiss(), 1.5)


class CustomKeyboard(GridLayout):
    def __init__(self, target_input, editor, **kwargs):
        super().__init__(cols=10, size_hint_y=None, height=dp(300), spacing=dp(3), padding=dp(5), **kwargs)
        self.target = target_input
        self.editor = editor
        self.last_key_time = 0

        # Layout matching "The Farmer Was Replaced" keyboard style
        # Row 1: Numbers + essential symbols
        # Row 2: Control flow + structure
        # Row 3: Game API (movement, actions)
        # Row 4: Operators + logic
        # Row 5: Navigation + Edit + Tab/Autocomplete

        keys = [
            # Row 1
            ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
            # Row 2 - Structure
            ['Tab↓', 'def', 'if', 'else:', 'for', 'in', 'range(', '):', ':', 'pass'],
            # Row 3 - Game API (Movement)
            ['move(', 'north', 'south', 'east', 'west', ')', 'harvest()', 'plant()', 'water()', 'next_day()'],
            # Row 4 - Game API (Shop/Utils) + Logic
            ['sell_hay(', 'buy_seeds(', 'buy_water(', 'can_harvest()', 'get_pos()', 'print(', ')', '==', '!=', '<'],
            # Row 5 - Operators
            ['+', '-', '*', '/', '//', '%', '**', '=', '+=', '-='],
            # Row 6 - Navigation / Edit
            ['←', '→', '↑', '↓', 'Del', 'Space', 'Enter', 'Run', 'Save', 'Load']
        ]

        for row in keys:
            for key in row:
                btn = Button(
                    text=key,
                    font_size=dp(11),
                    background_color=(0.12, 0.15, 0.2, 1),
                    color=(0.9, 0.95, 1, 1),
                    border=(1, 1, 1, 1),
                    bold=True if key in ['Tab↓', 'Run', 'Save', 'Load', 'Enter'] else False
                )
                btn.bind(on_press=self.on_key_press)
                self.add_widget(btn)

    def on_key_press(self, instance):
        key = instance.text
        ti = self.target
        
        if not ti.focus:
            ti.focus = True

        cursor = ti.cursor_index()

        # Special keys
        if key == 'Del':
            if cursor > 0:
                ti.text = ti.text[:cursor-1] + ti.text[cursor:]
                ti.cursor_index = cursor - 1
        elif key == 'Space':
            ti.insert_text(' ')
        elif key == 'Enter':
            ti.insert_text('\n')
        elif key == 'Tab↓':
            # Autocomplete trigger
            self.trigger_autocomplete()
        elif key == '←':
            ti.cursor_index = max(0, cursor - 1)
        elif key == '→':
            ti.cursor_index = min(len(ti.text), cursor + 1)
        elif key == '↑':
            self.move_cursor_up()
        elif key == '↓':
            self.move_cursor_down()
        elif key == 'Run':
            self.editor.on_run_callback(ti.text)
        elif key == 'Save':
            self.editor.save_code(instance)
        elif key == 'Load':
            self.editor.load_code(instance)
        else:
            # Insert key text
            ti.insert_text(key)
            # Check for autocomplete trigger (after typing identifier)
            if key.isalnum() or key in ['(', ')', '[', ']', '.', '_']:
                self.check_autocomplete()

    def trigger_autocomplete(self):
        # Get current word prefix
        cursor = self.target.cursor_index()
        text_before = self.target.text[:cursor]
        import re
        match = re.search(r'([a-zA-Z_][a-zA-Z0-9_]*)$', text_before)
        prefix = match.group(1) if match else ""
        self.editor.show_autocomplete(prefix)

    def check_autocomplete(self):
        # Auto-show after 3 chars typed
        cursor = self.target.cursor_index()
        text_before = self.target.text[:cursor]
        import re
        match = re.search(r'([a-zA-Z_][a-zA-Z0-9_]{2,})$', text_before)
        if match:
            self.editor.show_autocomplete(match.group(1))

    def move_cursor_up(self):
        ti = self.target
        cursor = ti.cursor_index()
        text = ti.text[:cursor]
        lines = text.split('\n')
        if len(lines) <= 1:
            return
        # Calculate column position
        col = len(lines[-1])
        # Go to previous line
        prev_line = lines[-2]
        new_cursor = cursor - len(lines[-1]) - 1 + min(col, len(prev_line))
        ti.cursor_index = max(0, new_cursor)

    def move_cursor_down(self):
        ti = self.target
        cursor = ti.cursor_index()
        text_before = ti.text[:cursor]
        text_after = ti.text[cursor:]
        lines_before = text_before.split('\n')
        lines_after = text_after.split('\n')
        if len(lines_after) <= 1:
            return
        col = len(lines_before[-1])
        next_line = lines_after[1] if len(lines_after) > 1 else ""
        new_cursor = cursor + len(lines_after[0]) + 1 + min(col, len(next_line))
        ti.cursor_index = min(len(ti.text), new_cursor)