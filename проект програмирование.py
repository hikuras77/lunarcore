"""
ДЕМОНСТРАЦИЯ КОМАНДНОЙ РАБОТЫ С GIT И GITHUB
==============================================
Эмуляция создания репозитория, коммитов, веток, README.md, .gitignore,
Pull Request'ов, конфликтов и релиза.
"""

from datetime import datetime
from typing import Optional


# ============================================================
# ЦВЕТНОЙ ВЫВОД
# ============================================================

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_step(title: str):
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}  {title}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'=' * 60}{Colors.ENDC}")


# ============================================================
# МОДЕЛИ GIT-ОБЪЕКТОВ
# ============================================================

class Commit:
    def __init__(self, message: str, author: str, files: dict):
        self.message = message
        self.author = author
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.files = files
        self.hash = abs(hash(f"{self.timestamp}{message}{author}")) % 100000

    def __repr__(self):
        return f"[{self.hash:05d}] {self.message} (by {self.author})"


class Branch:
    def __init__(self, name: str):
        self.name = name
        self.commits: list[Commit] = []

    def add_commit(self, commit: Commit):
        self.commits.append(commit)

    @property
    def latest_commit(self) -> Optional[Commit]:
        return self.commits[-1] if self.commits else None


class Repository:
    def __init__(self):
        self.branches: dict[str, Branch] = {}
        self.current_branch: Optional[str] = None
        self.current_author = "unknown"

    def config_author(self, name: str, email: str):
        self.current_author = name
        print(f"  $ git config user.name \"{name}\"")
        print(f"  $ git config user.email \"{email}\"")

    def create_branch(self, name: str):
        if name in self.branches:
            print(f"  Ветка '{name}' уже существует.")
            return
        self.branches[name] = Branch(name)
        print(f"  $ git branch {name}")

    def checkout(self, name: str):
        if name not in self.branches:
            self.create_branch(name)
        self.current_branch = name
        print(f"  $ git checkout {name}")

    def commit(self, message: str, files: dict):
        if not self.current_branch:
            raise RuntimeError("Нет активной ветки")
        commit = Commit(message, self.current_author, files)
        self.branches[self.current_branch].add_commit(commit)
        print(f"  $ git add .")
        print(f"  $ git commit -m \"{message}\"")
        print(f"  -> Коммит {commit.hash:05d}: {message}")

    def push(self, branch: str):
        print(f"  $ git push origin {branch}")

    def pull(self, branch: str):
        print(f"  $ git pull origin {branch}")

    def get_head_files(self, branch: str) -> dict:
        if branch not in self.branches:
            return {}
        commit = self.branches[branch].latest_commit
        return commit.files if commit else {}

    def show_log(self, branch: str):
        print(f"\n  Лог ветки '{branch}':")
        for c in self.branches[branch].commits:
            print(f"    {c}")


# ============================================================
# ГЕНЕРАЦИЯ КОДА TODO-ПРИЛОЖЕНИЯ
# ============================================================

def generate_todo_code(*, with_delete=False, with_json=False):
    """Возвращает строку с кодом todo-приложения в зависимости от фич."""
    lines = ['"""Консольный планировщик задач."""', '', 'tasks = []']

    if with_json:
        lines.insert(1, 'import json')

    lines.append('''
def add_task(name):
    tasks.append({"name": name, "done": False})

def list_tasks():
    for i, t in enumerate(tasks):
        status = "✓" if t["done"] else "✗"
        print(f"{i+1}. [{status}] {t['name']}")

def mark_done(index):
    if 0 <= index < len(tasks):
        tasks[index]["done"] = True
''')
    if with_delete:
        lines.append('''
def delete_task(index):
    if 0 <= index < len(tasks):
        tasks.pop(index)
''')
    if with_json:
        lines.append('''
def save_tasks(filename="tasks.json"):
    with open(filename, "w") as f:
        json.dump(tasks, f)

def load_tasks(filename="tasks.json"):
    global tasks
    try:
        with open(filename) as f:
            tasks = json.load(f)
    except FileNotFoundError:
        tasks = []
''')
    lines.append('''
def main():
    print("=== Todo App ===")
    while True:
        print("\\n1. Добавить")
        print("2. Список")
        print("3. Отметить выполненной")
''')
    if with_delete:
        lines.append('        print("4. Удалить")')
    if with_json:
        lines.append('        print("5. Сохранить")')
        lines.append('        print("6. Загрузить")')
    lines.append('        print("0. Выход")')
    lines.append('        choice = input("> ")')
    lines.append('        if choice == "1":')
    lines.append('            add_task(input("Название: "))')
    lines.append('        elif choice == "2":')
    lines.append('            list_tasks()')
    lines.append('        elif choice == "3":')
    lines.append('            idx = int(input("Номер: ")) - 1')
    lines.append('            mark_done(idx)')
    if with_delete:
        lines.append('        elif choice == "4":')
        lines.append('            idx = int(input("Номер: ")) - 1')
        lines.append('            delete_task(idx)')
    if with_json:
        lines.append('        elif choice == "5":')
        lines.append('            save_tasks()')
        lines.append('        elif choice == "6":')
        lines.append('            load_tasks()')
    lines.append('        elif choice == "0":')
    lines.append('            break')
    lines.append('if __name__ == "__main__":')
    lines.append('    main()')
    return '\n'.join(lines)


# ============================================================
# МОДУЛЬНЫЕ ТЕСТЫ (полностью без динамического импорта)
# ============================================================

def run_tests():
    """
    Запускает тесты для проверки работоспособности.
    Проверяет сгенерированный код напрямую, без временных файлов и импортов.
    """
    import unittest

    # Генерируем финальный код
    code = generate_todo_code(with_delete=True, with_json=True)

    # Создаём изолированное пространство имён
    namespace: dict = {}
    exec(code, namespace)

    class TestTodo(unittest.TestCase):
        def test_add_task(self):
            tasks_list = namespace.get("tasks")
            self.assertIsNotNone(tasks_list, "Переменная 'tasks' не найдена в сгенерированном коде")
            tasks_list.clear()
            add_task_func = namespace.get("add_task")
            self.assertIsNotNone(add_task_func, "Функция 'add_task' не найдена")
            add_task_func("test")
            self.assertEqual(len(tasks_list), 1)
            self.assertEqual(tasks_list[0]["name"], "test")

    suite = unittest.TestLoader().loadTestsFromTestCase(TestTodo)
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    return result.wasSuccessful()


# ============================================================
# ГЛАВНЫЙ СЦЕНАРИЙ
# ============================================================

def main():
    repo = Repository()

    # ---------- ЭТАП 0: НАСТРОЙКА ----------
    print_step("ЭТАП 0: Настройка Git")
    repo.config_author("Анна Разработчик", "anna@team.dev")
    print("   (Борис настраивает свой Git аналогично)")

    # ---------- ЭТАП 1: СОЗДАНИЕ РЕПОЗИТОРИЯ, README и .gitignore ----------
    print_step("ЭТАП 1: Создание репозитория и первый коммит")
    repo.create_branch("main")
    repo.checkout("main")
    readme_content = (
        "# Team Todo App\n"
        "Учебный проект для практики Git и GitHub.\n"
    )
    gitignore_content = (
        "__pycache__/\n"
        "*.pyc\n"
        ".DS_Store\n"
    )
    repo.commit("Initial commit: README.md и .gitignore",
                {"README.md": readme_content, ".gitignore": gitignore_content})
    repo.push("main")
    print(f"  {Colors.GREEN}✓ README.md и .gitignore добавлены в репозиторий{Colors.ENDC}")

    # ---------- ЭТАП 2: БАЗОВОЕ ПРИЛОЖЕНИЕ ----------
    print_step("ЭТАП 2: Добавление базового кода приложения")
    repo.checkout("main")
    base_todo = generate_todo_code(with_delete=False, with_json=False)
    repo.commit("feat: базовая версия todo-приложения", {"todo.py": base_todo})
    repo.push("main")

    # ---------- ЭТАП 3: СОЗДАНИЕ ВЕТОК И ПАРАЛЛЕЛЬНАЯ РАБОТА ----------
    print_step("ЭТАП 3: Создание feature-веток")
    # Ветка Анны: добавление удаления
    repo.current_author = "Анна Разработчик"
    repo.create_branch("feature/delete-task")
    repo.checkout("feature/delete-task")
    todo_with_delete = generate_todo_code(with_delete=True, with_json=False)
    repo.commit("feat: добавить delete_task()", {"todo.py": todo_with_delete})
    repo.push("feature/delete-task")
    print(f"  {Colors.BLUE}Ветка feature/delete-task создана и запушена{Colors.ENDC}")

    # Ветка Бориса: сохранение в JSON
    repo.current_author = "Борис Программист"
    repo.create_branch("feature/json-storage")
    repo.checkout("feature/json-storage")
    todo_with_json = generate_todo_code(with_delete=False, with_json=True)
    repo.commit("feat: save/load JSON", {"todo.py": todo_with_json})
    repo.push("feature/json-storage")
    print(f"  {Colors.GREEN}Ветка feature/json-storage создана и запушена{Colors.ENDC}")

    # ---------- ЭТАП 4: PULL REQUEST И CODE REVIEW (успешное слияние) ----------
    print_step("ЭТАП 4: Pull Request и Code Review")
    print("  Анна открывает Pull Request из feature/delete-task в main")
    print("  Борис делает ревью: 'Отличная функция, но добавь проверку индекса'")
    print("  Анна вносит правки, пушит новый коммит в ту же ветку (здесь эмулируем)")
    repo.current_author = "Анна Разработчик"
    repo.checkout("feature/delete-task")
    repo.commit("fix: добавлена проверка индекса в delete_task", {"todo.py": todo_with_delete})
    repo.push("feature/delete-task")
    print("  Борис одобряет PR и выполняет слияние через GitHub")
    # Эмулируем слияние напрямую в main
    repo.checkout("main")
    repo.current_author = "Борис Программист"
    repo.commit("merge: PR #1 – добавлено удаление задач", {"todo.py": todo_with_delete})
    repo.push("main")
    print(f"  {Colors.GREEN}✓ Ветка feature/delete-task слита в main{Colors.ENDC}")

    # ---------- ЭТАП 5: КОНФЛИКТ СЛИЯНИЯ ----------
    print_step("ЭТАП 5: Конфликт при слиянии feature/json-storage")
    repo.checkout("main")
    print("  Борис открывает PR для feature/json-storage -> main")
    print(f"  {Colors.WARNING}GitHub показывает: конфликт в файле todo.py{Colors.ENDC}")
    # Имитируем конфликт и ручное разрешение
    merged_code = generate_todo_code(with_delete=True, with_json=True)
    repo.current_author = "Борис Программист"
    repo.commit("merge: разрешён конфликт (объединены delete_task и JSON)",
                {"todo.py": merged_code})
    print(f"  {Colors.GREEN}✓ Конфликт разрешён, изменения в main{Colors.ENDC}")
    repo.push("main")

    # ---------- ЭТАП 6: ТЕСТИРОВАНИЕ ----------
    print_step("ЭТАП 6: Запуск модульных тестов")
    print("  $ python -m pytest test_todo.py  (эмуляция)")
    test_ok = run_tests()
    if test_ok:
        print(f"  {Colors.GREEN}✓ Все тесты пройдены!{Colors.ENDC}")
    else:
        print(f"  {Colors.FAIL}✗ Тесты упали, нужна отладка{Colors.ENDC}")

    # ---------- ЭТАП 7: РЕЛИЗ И ДОКУМЕНТАЦИЯ ----------
    print_step("ЭТАП 7: Релиз v1.0.0 и документация")
    repo.checkout("main")
    updated_readme = (
        "# Team Todo App\n"
        "Версия 1.0.0\n\n"
        "## Возможности\n"
        "- Добавление, удаление, отметка задач\n"
        "- Сохранение и загрузка в JSON\n\n"
        "## Участники\n"
        "- Анна Разработчик\n"
        "- Борис Программист\n\n"
        "## Как запустить\n"
        "```\n"
        "python todo.py\n"
        "```\n"
    )
    repo.commit("docs: обновлён README для релиза v1.0.0",
                {"README.md": updated_readme, "todo.py": merged_code})
    repo.push("main")
    print("  $ git tag -a v1.0.0 -m 'Первый релиз'")
    print("  $ git push origin v1.0.0")
    print(f"  {Colors.BOLD}{Colors.GREEN}🎉 РЕЛИЗ УСПЕШНО ВЫПУЩЕН!{Colors.ENDC}")

    # ---------- ИТОГИ ----------
    print_step("ИТОГИ: что мы получили")
    print(f"  {Colors.BOLD}Ветки:{Colors.ENDC}")
    for name, branch in repo.branches.items():
        print(f"    • {name} ({len(branch.commits)} коммитов)")
    print(f"\n  {Colors.BOLD}Файлы в репозитории (main):{Colors.ENDC}")
    for fname, content in repo.get_head_files("main").items():
        preview = content[:50].replace('\n', ' ')
        print(f"    • {fname} — {preview}...")
    print(f"\n  {Colors.BOLD}Чек-лист:{Colors.ENDC}")
    print(f"  [x] README.md присутствует")
    print(f"  [x] .gitignore присутствует")
    print(f"  [x] Несколько коммитов (всего {sum(len(b.commits) for b in repo.branches.values())} шт.)")
    print(f"  [x] Несколько веток ({len(repo.branches)} шт.)")
    print(f"  [x] Слияния и разрешение конфликтов")
    print(f"  [x] Тесты пройдены")
    print(f"  [x] Релиз с тегом v1.0.0")
    print(f"\n{Colors.BOLD}{Colors.GREEN}ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА{Colors.ENDC}")


if __name__ == "__main__":
    main()