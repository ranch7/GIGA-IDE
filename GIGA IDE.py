import sys
import os
import subprocess
import re
import webbrowser
import tempfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

class ModernUltimateIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("GIGA IDE")
        self.root.geometry("1200x800")
        
        # Палитра цветов в стиле VS Code Dark Modern
        self.bg_dark = "#1e1e1e"       # Основной фон редактора
        self.bg_sidebar = "#181818"    # Фон дерева файлов и тулбара
        self.bg_terminal = "#0e0e0e"   # Глубокий черный для терминала
        self.fg_text = "#d4d4d4"       # Светло-серый текст кода
        self.accent_blue = "#007acc"   # Акцентный синий
        self.btn_green = "#248a3d"     # Спокойный зеленый для запуска
        self.term_green = "#3cd070"    # Приятный цвет вывода в консоли
        
        self.root.configure(bg=self.bg_dark)
        self.current_file = None
        
        # По умолчанию открываем временную папку, чтобы дерево не было пустым
        self.current_dir = os.getcwd()
        
        self.apply_modern_theme()
        self.create_interface()
        self.bind_hotkeys()
        self.refresh_project_tree()
        self.run_syntax_highlight()

    def apply_modern_theme(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Глобальные сбросы стилей на плоские (Flat)
        style.configure('.', background=self.bg_sidebar, foreground=self.fg_text, font=("Segoe UI", 10), borderwidth=0, relief="flat")
        style.configure('TFrame', background=self.bg_sidebar)
        
        # Стилизация дерева файлов (Проводника)
        style.configure('Treeview', 
                        background=self.bg_sidebar, 
                        fieldbackground=self.bg_sidebar, 
                        foreground="#b5b5b5", 
                        rowheight=28, 
                        borderwidth=0)
        style.map('Treeview', background=[('selected', self.accent_blue)], foreground=[('selected', '#ffffff')])
        
        # Стилизация выпадающего списка
        style.configure('TCombobox', 
                        fieldbackground=self.bg_dark, 
                        background=self.bg_sidebar, 
                        foreground=self.fg_text, 
                        arrowcolor=self.fg_text,
                        borderwidth=1)

    def create_interface(self):
        # 1. Тулбар (Верхнее стильное меню управления)
        toolbar = tk.Frame(self.root, bg=self.bg_sidebar, height=45)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=2)
        
        # Общие настройки для плоских кнопок
        btn_style = {"bg": "#2d2d2d", "fg": self.fg_text, "activebackground": self.accent_blue, "activeforeground": "white", "bd": 0, "padx": 14, "pady": 6, "font": ("Segoe UI", 9, "bold"), "cursor": "hand2", "relief": "flat"}
        
        tk.Button(toolbar, text="📁 Открыть файл", command=self.open_file, **btn_style).pack(side=tk.LEFT, padx=3)
        tk.Button(toolbar, text="📂 Открыть папку", command=self.open_folder, **btn_style).pack(side=tk.LEFT, padx=3)
        tk.Button(toolbar, text="💾 Сохранить", command=self.save_file, **btn_style).pack(side=tk.LEFT, padx=3)
        
        # Кнопка Запуска (Выделенная, плоская)
        self.btn_run = tk.Button(
            toolbar, 
            text="▶ ЗАПУСТИТЬ КОД", 
            command=self.run_code_logic, 
            bg=self.btn_green, 
            fg="white", 
            activebackground="#1e6e30", 
            activeforeground="white", 
            bd=0, 
            padx=20, 
            pady=6, 
            font=("Segoe UI", 10, "bold"), 
            cursor="hand2",
            relief="flat"
        )
        self.btn_run.pack(side=tk.LEFT, padx=25)
        
        # Выбор языка
        tk.Label(toolbar, text="Язык:", bg=self.bg_sidebar, fg="#858585", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=5)
        self.lang_var = tk.StringVar(value="Python")
        self.lang_menu = ttk.Combobox(toolbar, textvariable=self.lang_var, values=["Python", "JavaScript", "HTML", "C++", "C#", "Java", "Go"], state="readonly", width=12)
        self.lang_menu.pack(side=tk.LEFT, padx=5)
        self.lang_menu.bind("<<ComboboxSelected>>", lambda e: self.run_syntax_highlight())

        # 2. Главная рабочая зона (Разделитель: Проводник / Редактор)
        main_splitter = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg="#2d2d2d", sashwidth=3, bd=0)
        main_splitter.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        
        # Левый сайдбар (Проводник)
        sidebar_frame = tk.Frame(main_splitter, bg=self.bg_sidebar)
        main_splitter.add(sidebar_frame, minsize=200, width=240)
        
        lbl_title = tk.Label(sidebar_frame, text=" СТРУКТУРА ПРОЕКТА", bg=self.bg_sidebar, fg="#6e6e6e", font=("Segoe UI", 8, "bold"))
        lbl_title.pack(side=tk.TOP, anchor=tk.W, pady=6, padx=5)
        
        self.file_tree = ttk.Treeview(sidebar_frame, show="tree", selectmode="browse")
        self.file_tree.pack(fill=tk.BOTH, expand=True, padx=4, pady=2)
        self.file_tree.bind("<<TreeviewSelect>>", self.on_tree_item_selected)
        
        # Правая часть (Разделитель: Код / Терминал)
        right_splitter = tk.PanedWindow(main_splitter, orient=tk.VERTICAL, bg="#2d2d2d", sashwidth=3, bd=0)
        main_splitter.add(right_splitter, minsize=600)
        
        # Зона текстового редактора
        editor_wrapper = tk.Frame(right_splitter, bg=self.bg_dark)
        right_splitter.add(editor_wrapper, minsize=300, height=480)
        
        self.editor = scrolledtext.ScrolledText(
            editor_wrapper, 
            bg=self.bg_dark, 
            fg=self.fg_text, 
            insertbackground="white", # Курсор
            font=("Consolas", 12), 
            undo=True, 
            bd=0, 
            padx=12, 
            pady=12,
            highlightthickness=0
        )
        self.editor.pack(fill=tk.BOTH, expand=True)
        self.editor.bind("<KeyRelease>", self.on_editor_typing)
        
        # Текст приветствия
        self.editor.insert(tk.END, "# Напиши код и сразу жми кнопку Запуск без сохранения!\nprint('Привет! Терминал работает в реальном времени.')\n")
        
        # Зона современной консоли
        console_wrapper = tk.Frame(right_splitter, bg=self.bg_terminal)
        right_splitter.add(console_wrapper, minsize=160)
        
        lbl_console = tk.Label(console_wrapper, text=" ТЕРМИНАЛ ВЫВОДА СИСТЕМЫ", bg=self.bg_terminal, fg="#5e5e5e", font=("Segoe UI", 8, "bold"))
        lbl_console.pack(side=tk.TOP, anchor=tk.W, pady=4, padx=8)
        
        self.terminal = scrolledtext.ScrolledText(
            console_wrapper, 
            bg=self.bg_terminal, 
            fg=self.term_green, 
            font=("Consolas", 11), 
            bd=0,
            padx=12,
            pady=8,
            highlightthickness=0
        )
        self.terminal.pack(fill=tk.BOTH, expand=True)

    def bind_hotkeys(self):
        self.root.bind("<Control-n>", lambda e: self.create_new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-r>", lambda e: self.run_code_logic())
        self.root.bind("<F5>", lambda e: self.run_code_logic())

    # --- Логика Проводника файлов ---
    def refresh_project_tree(self):
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
        
        root_node = self.file_tree.insert("", "end", text=f" 📂 {os.path.basename(self.current_dir)}", open=True)
        try:
            for entity in os.listdir(self.current_dir):
                if not entity.startswith('.'):
                    full_path = os.path.join(self.current_dir, entity)
                    icon = "📄 " if os.path.isfile(full_path) else "📁 "
                    self.file_tree.insert(root_node, "end", text=f"{icon}{entity}", values=[full_path])
        except Exception:
            pass

    def on_tree_item_selected(self, event):
        selected = self.file_tree.selection()
        if not selected: return
        item_data = self.file_tree.item(selected)
        if 'values' in item_data and item_data['values']:
            target_path = item_data['values'][0]
            if os.path.isfile(target_path):
                self.view_file(target_path)

    # --- Управление файлами ---
    def create_new_file(self):
        self.current_file = None
        self.editor.delete(1.0, tk.END)
        self.root.title("ПайСтудия Neo IDE - Новый файл")

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[
            ("Все файлы", "*.py *.js *.html *.cpp *.cs *.java *.go"),
            ("Python", "*.py"), ("JavaScript", "*.js"), ("HTML", "*.html")
        ])
        if path: self.view_file(path)

    def open_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.current_dir = folder
            self.refresh_project_tree()

    def view_file(self, path):
        self.current_file = path
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            self.editor.delete(1.0, tk.END)
            self.editor.insert(tk.END, f.read())
            
        ext = os.path.splitext(path)[1]
        mapping = {'.py': 'Python', '.js': 'JavaScript', '.html': 'HTML', '.cpp': 'C++', '.cs': 'C#', '.java': 'Java', '.go': 'Go'}
        if ext in mapping:
            self.lang_var.set(mapping[ext])
            
        self.root.title(f"ПайСтудия Neo IDE - {os.path.basename(path)}")
        self.run_syntax_highlight()

    def save_file(self):
        if not self.current_file:
            lang = self.lang_var.get()
            ext_map = {'Python': '.py', 'JavaScript': '.js', 'HTML': '.html', 'C++': '.cpp', 'C#': '.cs', 'Java': '.java', 'Go': '.go'}
            ext = ext_map.get(lang, '.txt')
            self.current_file = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[("Исходный код", f"*{ext}")])
            
        if self.current_file:
            with open(self.current_file, "w", encoding="utf-8") as f:
                f.write(self.editor.get(1.0, tk.END))
            self.root.title(f"ПайСтудия Neo IDE - {os.path.basename(self.current_file)}")
            self.refresh_project_tree()
            return True
        return False

    # --- Умная живая подсветка ---
    def run_syntax_highlight(self):
        self.editor.tag_configure("keyword", foreground="#569cd6", font=("Consolas", 12, "bold"))
        self.editor.tag_configure("string", foreground="#ce9178")
        self.editor.tag_configure("comment", foreground="#6a9955", font=("Consolas", 12, "italic"))
        self.editor.tag_configure("number", foreground="#b5cea8")
        
        for tag in ["keyword", "string", "comment", "number"]:
            self.editor.tag_remove(tag, "1.0", tk.END)
            
        raw_text = self.editor.get("1.0", tk.END)
        
        regex_keywords = r'\b(false|true|None|True|False|if|else|elif|while|for|in|return|def|class|import|from|as|public|private|static|void|int|string|float|double|fn|main|package|var|let|const|function|new|struct|namespace|using)\b'
        regex_strings = r'(\".*?\"|\'.*?\')'
        regex_comments = r'(#.*?$|//.*?$)'
        regex_numbers = r'\b(\d+)\b'
        
        self.apply_regex(regex_keywords, "keyword", raw_text)
        self.apply_regex(regex_strings, "string", raw_text)
        self.apply_regex(regex_comments, "comment", raw_text)
        self.apply_regex(regex_numbers, "number", raw_text)

    def apply_regex(self, pattern, tag, text):
        for match in re.finditer(pattern, text, flags=re.MULTILINE):
            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"
            self.editor.tag_add(tag, start, end)

    def on_editor_typing(self, event):
        if event.keysym not in ('Control_L', 'Control_R', 'Shift_L', 'Shift_R', 'Alt_L', 'Alt_R'):
            self.run_syntax_highlight()

    # --- Революционный движок запуска кода ---
    def run_code_logic(self):
        self.terminal.delete(1.0, tk.END)
        code_content = self.editor.get(1.0, tk.END).strip()
        lang = self.lang_var.get()
        
        # Определяем расширение на основе выбранного языка
        ext_map = {'Python': '.py', 'JavaScript': '.js', 'HTML': '.html', 'C++': '.cpp', 'C#': '.cs', 'Java': '.java', 'Go': '.go'}
        current_ext = ext_map.get(lang, '.txt')
        
        # Если файл сохранен на ПК — запускаем его актуальную версию, иначе — создаем скрытый темп-файл
        if self.current_file and self.current_file.endswith(current_ext):
            with open(self.current_file, "w", encoding="utf-8") as f:
                f.write(code_content)
            exec_path = self.current_file
        else:
            # Создаем временный файл в скрытом кэше ОС, чтобы пользователю не приходилось сохранять вручную
            temp_file = tempfile.NamedTemporaryFile(suffix=current_ext, delete=False, mode="w", encoding="utf-8")
            temp_file.write(code_content)
            temp_file.close()
            exec_path = temp_file.name
            
        self.terminal.insert(tk.END, f"🚀 Запуск потока [{lang}]... Выполнение кода на лету:\n")
        self.terminal.insert(tk.END, "—"*60 + "\n")
        self.terminal.update()

        file_dir = os.path.dirname(exec_path)
        filename_no_ext = os.path.splitext(os.path.basename(exec_path))[0]

        try:
            if lang == "Python":
                self.launch_subprocesses([sys.executable, exec_path])
            elif lang == "JavaScript":
                self.launch_subprocesses(["node", exec_path])
            elif lang == "HTML":
                with open("index.html", "w", encoding="utf-8") as f:
                    f.write(code_content)
                webbrowser.open(os.path.abspath("index.html"))
                self.terminal.insert(tk.END, "🌐 Страница index.html создана и открыта в браузере.\n")
            elif lang == "C++":
                binary = os.path.join(file_dir, "temp_build.exe" if os.name == 'nt' else "./temp_build")
                res = subprocess.run(["g++", exec_path, "-o", binary], capture_output=True, text=True)
                if res.returncode == 0: self.launch_subprocesses([binary])
                else: self.terminal.insert(tk.END, f"❌ Ошибка компиляции C++:\n{res.stderr}")
            elif lang == "C#":
                binary = os.path.join(file_dir, "temp_build_cs.exe")
                res = subprocess.run(["csc", f"/out:{binary}", exec_path], capture_output=True, text=True)
                if res.returncode == 0: self.launch_subprocesses([binary])
                else: self.terminal.insert(tk.END, f"❌ Ошибка компиляции C#:\n{res.stderr}")
            elif lang == "Java":
                res = subprocess.run(["javac", exec_path], capture_output=True, text=True)
                if res.returncode == 0: self.launch_subprocesses(["java", "-cp", file_dir, filename_no_ext])
                else: self.terminal.insert(tk.END, f"❌ Ошибка компиляции Java:\n{res.stderr}")
            elif lang == "Go":
                self.launch_subprocesses(["go", "run", exec_path])
                
        except FileNotFoundError:
            self.terminal.insert(tk.END, f"⚠️ Не найден интерпретатор/компилятор для {lang}.\nУстановите его в систему и добавьте в переменные окружения PATH.")
        except Exception as e:
            self.terminal.insert(tk.END, f"❌ Ошибка выполнения процесса:\n{str(e)}")
            
        # Удаляем временный файл, если запуск был из кэша памяти
        if not self.current_file or not self.current_file.endswith(current_ext):
            try: os.remove(exec_path)
            except: pass

    def launch_subprocesses(self, cmd):
        # Корректный перехват и декодирование терминального потока (поддерживает UTF-8 и CP866 Windows)
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = proc.communicate()
        
        for output in [stdout, stderr]:
            if output:
                try:
                    decoded = output.decode('utf-8')
                except UnicodeDecodeError:
                    decoded = output.decode('cp866', errors='ignore')
                self.terminal.insert(tk.END, decoded)
                
        self.terminal.insert(tk.END, f"\n" + "—"*60 + f"\nПроцесс завершен. Код ответа ОС: {proc.returncode}\n")

if __name__ == "__main__":
    window = tk.Tk()
    app = ModernUltimateIDE(window)
    window.mainloop()
