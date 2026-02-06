import sys
import json
import os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

class ProgressItem:
    def __init__(self, name="", current=0, total=100, unit="exp"):
        self.name = name
        self.current = current
        self.total = total
        self.unit = unit
        
    def get_percentage(self):
        if self.total == 0:
            return 0
        return (self.current / self.total) * 100
    
    def get_remaining(self):
        return max(0, self.total - self.current)
    
    def to_dict(self):
        return {
            "name": self.name,
            "current": self.current,
            "total": self.total,
            "unit": self.unit
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data.get("name", ""),
            current=data.get("current", 0),
            total=data.get("total", 100),
            unit=data.get("unit", "exp")
        )

class QuestItem:
    def __init__(self, title="", description="", progress_type="", goal=0, reward=0, completed=False):
        self.title = title
        self.description = description
        self.progress_type = progress_type
        self.goal = goal
        self.reward = reward
        self.completed = completed
        self.id = os.urandom(8).hex()  # Уникальный ID для каждого квеста
        
    def get_current_progress(self, progress_items):
        """Получает текущий прогресс для этого квеста из общего прогресса"""
        if self.progress_type in progress_items:
            return progress_items[self.progress_type].current
        return 0
    
    def get_progress_percentage(self, progress_items):
        """Получает процент выполнения квеста"""
        current = self.get_current_progress(progress_items)
        if self.goal == 0:
            return 100 if self.completed else 0
        percentage = (current / self.goal) * 100
        return min(100, percentage)
    
    def check_completion(self, progress_items):
        """Проверяет, выполнен ли квест"""
        if not self.completed:
            current = self.get_current_progress(progress_items)
            if current >= self.goal:
                self.completed = True
        return self.completed
        
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "progress_type": self.progress_type,
            "goal": self.goal,
            "reward": self.reward,
            "completed": self.completed
        }
    
    @classmethod
    def from_dict(cls, data):
        quest = cls(
            title=data.get("title", ""),
            description=data.get("description", ""),
            progress_type=data.get("progress_type", ""),
            goal=data.get("goal", 0),
            reward=data.get("reward", 0),
            completed=data.get("completed", False)
        )
        quest.id = data.get("id", os.urandom(8).hex())
        return quest

class GamingInterface(QMainWindow):
    def __init__(self):
        super().__init__()
        self.progress_items = {}
        self.quests = []
        self.current_progress_type = "Reading"
        self.current_theme = "dark"
        self.init_default_progress()
        self.load_data()
        self.initUI()
        self.apply_theme(self.current_theme)
        
    def init_default_progress(self):
        """Инициализация прогрессов по умолчанию"""
        default_items = {
            "Reading": ProgressItem("Reading", 100, 500, "pages"),
            "Training": ProgressItem("Training", 30, 100, "sessions"),
            "Learning": ProgressItem("Learning", 45, 200, "hours"),
            "Programming": ProgressItem("Programming", 250, 1000, "lines")
        }
        self.progress_items = default_items
        
    def load_data(self):
        """Загрузка данных из файлов"""
        try:
            # Загрузка прогресса
            if os.path.exists("progress_data.json"):
                with open("progress_data.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for key, item_data in data.items():
                        if key in self.progress_items:
                            self.progress_items[key] = ProgressItem.from_dict(item_data)
        except Exception as e:
            print(f"Ошибка загрузки прогресса: {e}")
        
        # Загрузка квестов
        try:
            if os.path.exists("quests_data.json"):
                with open("quests_data.json", "r", encoding="utf-8") as f:
                    quests_data = json.load(f)
                    self.quests = [QuestItem.from_dict(q) for q in quests_data]
        except Exception as e:
            print(f"Ошибка загрузки квестов: {e}")
    
    def save_progress(self):
        """Сохранение прогресса в файл"""
        try:
            data = {key: item.to_dict() for key, item in self.progress_items.items()}
            with open("progress_data.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения прогресса: {e}")
    
    def save_quests(self):
        """Сохранение квестов в файл"""
        try:
            data = [quest.to_dict() for quest in self.quests]
            with open("quests_data.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения квестов: {e}")
    
    def calculate_level(self, total_exp):
        """Расчет уровня: каждые 5*2^n единиц опыта"""
        level = 0
        exp_needed = 5
        
        while total_exp >= exp_needed:
            total_exp -= exp_needed
            level += 1
            exp_needed *= 2
        
        return level, exp_needed - total_exp
    
    def initUI(self):
        # Основные настройки окна
        self.setWindowTitle('Геймифицированный интерфейс')
        self.setFixedSize(600, 900)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)
        
        # Верхняя панель с кнопками
        top_panel = self.create_top_panel()
        main_layout.addLayout(top_panel)
        
        # Выбор типа прогресса
        type_selector = self.create_type_selector()
        main_layout.addLayout(type_selector)
        
        # Виджет с информацией об уровне (увеличен)
        level_widget = self.create_level_widget()
        main_layout.addWidget(level_widget)
        
        # Основной прогресс бар
        progress_section = self.create_progress_section()
        main_layout.addLayout(progress_section)
        
        # Панель управления прогрессом (уменьшенные кнопки)
        control_panel = self.create_control_panel()
        main_layout.addLayout(control_panel)
        
        # Панель редактирования целей
        edit_panel = self.create_edit_panel()
        main_layout.addLayout(edit_panel)
        
        # Разделитель
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setObjectName("separator")
        main_layout.addWidget(separator)
        
        # Панель создания квестов (улучшена)
        quests_panel = self.create_quests_panel()
        main_layout.addLayout(quests_panel)
        
        # Область для контента (увеличена)
        content_area = self.create_content_area()
        main_layout.addWidget(content_area, 1)
        
        # Обновляем отображение прогресса
        self.update_progress_display()
        
    def create_top_panel(self):
        """Создает верхнюю панель с кнопками"""
        top_layout = QHBoxLayout()
        top_layout.setSpacing(8)
        
        # Кнопка Quest
        self.quest_btn = QPushButton('📋 Quest')
        self.quest_btn.setIconSize(QSize(20, 20))
        self.quest_btn.clicked.connect(self.show_quests)
        
        # Кнопка Progress
        self.progress_btn = QPushButton('📊 Progress')
        self.progress_btn.setIconSize(QSize(20, 20))
        self.progress_btn.clicked.connect(self.show_progress)
        
        # Кнопка Help
        self.help_btn = QPushButton('❓ Help')
        self.help_btn.setIconSize(QSize(20, 20))
        self.help_btn.clicked.connect(self.show_help)
        
        # Выбор темы вместо кнопки Save
        theme_layout = QHBoxLayout()
        theme_layout.setSpacing(5)
        
        theme_label = QLabel("Theme:")
        theme_label.setObjectName("themeLabel")
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["dark", "purple", "aqua", "green", "light"])
        self.theme_combo.setCurrentText(self.current_theme)
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        self.theme_combo.setFixedWidth(100)
        
        theme_layout.addWidget(theme_label)
        theme_layout.addWidget(self.theme_combo)
        
        top_layout.addWidget(self.quest_btn)
        top_layout.addWidget(self.progress_btn)
        top_layout.addWidget(self.help_btn)
        top_layout.addStretch()
        top_layout.addLayout(theme_layout)
        
        return top_layout
    
    def create_type_selector(self):
        """Создает селектор типа прогресса"""
        selector_layout = QHBoxLayout()
        selector_layout.setSpacing(8)
        
        label = QLabel("Progress type:")
        label.setObjectName("typeLabel")
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Reading", "Training", "Learning", "Programming"])
        self.type_combo.currentTextChanged.connect(self.on_progress_type_changed)
        
        selector_layout.addWidget(label)
        selector_layout.addWidget(self.type_combo)
        selector_layout.addStretch()
        
        return selector_layout
    
    def create_level_widget(self):
        """Создает виджет с информацией об уровне (увеличен)"""
        level_container = QWidget()
        level_container.setFixedHeight(0)  # Увеличено
        
        layout = QVBoxLayout(level_container)
        layout.setContentsMargins(25, 30, 25, 30)  # Увеличены отступы
        
        # Заголовок (поднят выше)
        title_label = QLabel('YOUR LEVEL')
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setObjectName("levelTitle")
        
        # Уровень (увеличенный текст)
        self.level_label = QLabel('1')
        self.level_label.setAlignment(Qt.AlignCenter)
        self.level_label.setObjectName("levelValue")
        
        # Опыт до следующего уровня
        self.next_level_label = QLabel()
        self.next_level_label.setAlignment(Qt.AlignCenter)
        self.next_level_label.setObjectName("nextLevelLabel")
        
        layout.addWidget(title_label)
        layout.addWidget(self.level_label)
        layout.addWidget(self.next_level_label)
        
        return level_container
    
    def create_progress_section(self):
        """Создает секцию с прогресс баром и информацией"""
        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(10)
        
        # Название текущего прогресса
        self.progress_name_label = QLabel()
        self.progress_name_label.setAlignment(Qt.AlignCenter)
        self.progress_name_label.setObjectName("progressNameLabel")
        
        # Прогресс бар
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(30)
        
        # Информация о прогрессе
        progress_info_layout = QHBoxLayout()
        
        self.current_label = QLabel()
        self.current_label.setObjectName("currentLabel")
        
        self.percentage_label = QLabel()
        self.percentage_label.setAlignment(Qt.AlignCenter)
        self.percentage_label.setObjectName("percentageLabel")
        
        self.remaining_label = QLabel()
        self.remaining_label.setObjectName("remainingLabel")
        
        progress_info_layout.addWidget(self.current_label)
        progress_info_layout.addStretch()
        progress_info_layout.addWidget(self.percentage_label)
        progress_info_layout.addStretch()
        progress_info_layout.addWidget(self.remaining_label)
        
        progress_layout.addWidget(self.progress_name_label)
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addLayout(progress_info_layout)
        
        return progress_layout
    
    def create_control_panel(self):
        """Создает панель управления прогрессом (уменьшенные кнопки)"""
        control_layout = QHBoxLayout()
        control_layout.setSpacing(5)
        
        # Кнопки с уменьшенным размером
        self.minus10_btn = QPushButton("-10")
        self.minus10_btn.setFixedSize(45, 35)
        self.minus10_btn.clicked.connect(lambda: self.adjust_progress(-10))
        
        self.minus5_btn = QPushButton("-5")
        self.minus5_btn.setFixedSize(40, 35)
        self.minus5_btn.clicked.connect(lambda: self.adjust_progress(-5))
        
        self.minus1_btn = QPushButton("-1")
        self.minus1_btn.setFixedSize(40, 35)
        self.minus1_btn.clicked.connect(lambda: self.adjust_progress(-1))
        
        # Поле ввода для ручной установки
        manual_layout = QHBoxLayout()
        manual_label = QLabel("Set:")
        manual_label.setObjectName("manualLabel")
        
        self.manual_input = QSpinBox()
        self.manual_input.setRange(0, 999999)
        self.manual_input.setFixedWidth(80)
        self.manual_input.setButtonSymbols(QSpinBox.NoButtons)
        self.manual_input.valueChanged.connect(self.on_manual_input_changed)
        
        manual_layout.addWidget(manual_label)
        manual_layout.addWidget(self.manual_input)
        manual_layout.addStretch()
        
        # Кнопки с уменьшенным размером
        self.plus1_btn = QPushButton("+1")
        self.plus1_btn.setFixedSize(40, 35)
        self.plus1_btn.clicked.connect(lambda: self.adjust_progress(1))
        
        self.plus5_btn = QPushButton("+5")
        self.plus5_btn.setFixedSize(40, 35)
        self.plus5_btn.clicked.connect(lambda: self.adjust_progress(5))
        
        self.plus10_btn = QPushButton("+10")
        self.plus10_btn.setFixedSize(45, 35)
        self.plus10_btn.clicked.connect(lambda: self.adjust_progress(10))
        
        control_layout.addWidget(self.minus10_btn)
        control_layout.addWidget(self.minus5_btn)
        control_layout.addWidget(self.minus1_btn)
        control_layout.addLayout(manual_layout)
        control_layout.addWidget(self.plus1_btn)
        control_layout.addWidget(self.plus5_btn)
        control_layout.addWidget(self.plus10_btn)
        
        return control_layout
    
    def create_edit_panel(self):
        """Создает панель редактирования целей"""
        edit_layout = QGridLayout()
        edit_layout.setSpacing(6)
        
        # Редактирование цели
        goal_label = QLabel("Goal:")
        goal_label.setObjectName("goalLabel")
        
        self.goal_input = QSpinBox()
        self.goal_input.setRange(1, 999999)
        self.goal_input.setFixedWidth(80)
        self.goal_input.setButtonSymbols(QSpinBox.NoButtons)
        self.goal_input.valueChanged.connect(self.on_goal_changed)
        
        # Редактирование единиц измерения
        unit_label = QLabel("Units:")
        unit_label.setObjectName("unitLabel")
        
        self.unit_input = QLineEdit()
        self.unit_input.setFixedWidth(80)
        self.unit_input.setPlaceholderText("units")
        self.unit_input.textChanged.connect(self.on_unit_changed)
        
        # Кнопка сброса
        self.reset_btn = QPushButton("🔄 Reset")
        self.reset_btn.setFixedWidth(70)
        self.reset_btn.clicked.connect(self.reset_current_progress)
        self.reset_btn.setToolTip("Сбросить текущий прогресс до 0")
        
        # Информация о всех прогрессах
        self.all_progress_btn = QPushButton("📈 All")
        self.all_progress_btn.setFixedWidth(60)
        self.all_progress_btn.clicked.connect(self.show_all_progress)
        
        edit_layout.addWidget(goal_label, 0, 0)
        edit_layout.addWidget(self.goal_input, 0, 1)
        edit_layout.addWidget(unit_label, 0, 2)
        edit_layout.addWidget(self.unit_input, 0, 3)
        edit_layout.addWidget(self.reset_btn, 0, 4)
        edit_layout.addWidget(self.all_progress_btn, 0, 5)
        
        return edit_layout
    
    def create_quests_panel(self):
        """Создает панель управления квестами"""
        quests_layout = QVBoxLayout()
        quests_layout.setSpacing(8)
        
        # Панель создания квеста
        create_quest_layout = QGridLayout()
        create_quest_layout.setSpacing(5)
        
        # Поля ввода для создания квеста
        title_label = QLabel("Title:")
        title_label.setObjectName("questTitleLabel")
        self.quest_title_input = QLineEdit()
        self.quest_title_input.setPlaceholderText("Quest title")
        self.quest_title_input.setFixedHeight(30)
        
        desc_label = QLabel("Description:")
        desc_label.setObjectName("questDescLabel")
        self.quest_desc_input = QLineEdit()
        self.quest_desc_input.setPlaceholderText("Quest description")
        self.quest_desc_input.setFixedHeight(30)
        
        type_label = QLabel("Type:")
        type_label.setObjectName("questTypeLabel")
        self.quest_type_combo = QComboBox()
        self.quest_type_combo.addItems(["Reading", "Training", "Learning", "Programming"])
        self.quest_type_combo.setFixedHeight(30)
        
        goal_label = QLabel("Goal:")
        goal_label.setObjectName("questGoalLabel")
        self.quest_goal_input = QSpinBox()
        self.quest_goal_input.setRange(1, 9999)
        self.quest_goal_input.setValue(100)
        self.quest_goal_input.setFixedHeight(30)
        
        reward_label = QLabel("Reward:")
        reward_label.setObjectName("questRewardLabel")
        self.quest_reward_input = QDoubleSpinBox()
        self.quest_reward_input.setRange(0, 1000)
        self.quest_reward_input.setValue(10)
        self.quest_reward_input.setPrefix("+")
        self.quest_reward_input.setSuffix(" exp")
        self.quest_reward_input.setFixedHeight(30)
        
        # Кнопки управления квестами
        btn_layout = QHBoxLayout()
        self.create_quest_btn = QPushButton("➕ Create Quest")
        self.create_quest_btn.clicked.connect(self.create_quest)
        
        self.delete_quest_btn = QPushButton("🗑️ Delete Quest")
        self.delete_quest_btn.clicked.connect(self.delete_quest_dialog)
        self.delete_quest_btn.setEnabled(len(self.quests) > 0)
        
        btn_layout.addWidget(self.create_quest_btn)
        btn_layout.addWidget(self.delete_quest_btn)
        
        # Добавляем поля ввода
        create_quest_layout.addWidget(title_label, 0, 0)
        create_quest_layout.addWidget(self.quest_title_input, 0, 1, 1, 3)
        
        create_quest_layout.addWidget(desc_label, 1, 0)
        create_quest_layout.addWidget(self.quest_desc_input, 1, 1, 1, 3)
        
        create_quest_layout.addWidget(type_label, 2, 0)
        create_quest_layout.addWidget(self.quest_type_combo, 2, 1)
        
        create_quest_layout.addWidget(goal_label, 2, 2)
        create_quest_layout.addWidget(self.quest_goal_input, 2, 3)
        
        create_quest_layout.addWidget(reward_label, 3, 0)
        create_quest_layout.addWidget(self.quest_reward_input, 3, 1)
        
        quests_layout.addLayout(create_quest_layout)
        quests_layout.addLayout(btn_layout)
        
        return quests_layout
    
    def create_content_area(self):
        """Создает область для отображения контента (увеличена)"""
        content_widget = QTextEdit()
        content_widget.setReadOnly(True)
        content_widget.setPlaceholderText('Здесь будет отображаться информация в зависимости от выбранной вкладки')
        content_widget.setObjectName("contentArea")
        
        return content_widget
    
    def on_progress_type_changed(self, progress_type):
        """Обработчик изменения типа прогресса"""
        self.current_progress_type = progress_type
        self.update_progress_display()
    
    def update_progress_display(self):
        """Обновляет отображение текущего прогресса"""
        if self.current_progress_type not in self.progress_items:
            return
            
        item = self.progress_items[self.current_progress_type]
        
        # Обновляем название
        self.progress_name_label.setText(f"{item.name} Progress")
        
        # Обновляем прогресс бар
        percentage = item.get_percentage()
        self.progress_bar.setRange(0, item.total)
        self.progress_bar.setValue(item.current)
        self.progress_bar.setFormat(f"{percentage:.1f}%")
        
        # Обновляем информацию
        self.current_label.setText(f"Done: {item.current}/{item.total} {item.unit}")
        self.percentage_label.setText(f"{percentage:.1f}%")
        self.remaining_label.setText(f"Remaining: {item.get_remaining()} {item.unit}")
        
        # Обновляем поля ввода
        self.manual_input.setValue(item.current)
        self.goal_input.setValue(item.total)
        self.unit_input.setText(item.unit)
        
        # Обновляем уровень
        total_exp = sum(p.current for p in self.progress_items.values())
        level, exp_to_next = self.calculate_level(total_exp)
        self.level_label.setText(str(level))
        self.next_level_label.setText(f"Next level in: {exp_to_next} exp")
        
        # Проверяем выполнение всех квестов при обновлении прогресса
        self.check_all_quests_completion()
        
        # Обновляем состояние кнопки удаления квестов
        self.delete_quest_btn.setEnabled(len(self.quests) > 0)
        
        # Если открыта вкладка Quest, обновляем её
        if self.quest_btn.isChecked():
            self.show_quests()
    
    def adjust_progress(self, amount):
        """Изменяет текущий прогресс на указанное значение"""
        if self.current_progress_type in self.progress_items:
            item = self.progress_items[self.current_progress_type]
            new_value = max(0, item.current + amount)
            item.current = new_value
            
            # Проверяем выполнение квестов при изменении прогресса
            self.check_quests_for_type(self.current_progress_type)
            
            self.update_progress_display()
            self.save_progress()
    
    def on_manual_input_changed(self, value):
        """Обработчик ручного ввода значения"""
        if self.current_progress_type in self.progress_items:
            item = self.progress_items[self.current_progress_type]
            item.current = value
            
            # Проверяем выполнение квестов при изменении прогресса
            self.check_quests_for_type(self.current_progress_type)
            
            self.update_progress_display()
            self.save_progress()
    
    def on_goal_changed(self, value):
        """Обработчик изменения цели"""
        if self.current_progress_type in self.progress_items:
            item = self.progress_items[self.current_progress_type]
            item.total = value
            self.update_progress_display()
            self.save_progress()
    
    def on_unit_changed(self, text):
        """Обработчик изменения единиц измерения"""
        if self.current_progress_type in self.progress_items:
            item = self.progress_items[self.current_progress_type]
            item.unit = text if text else "units"
            self.update_progress_display()
            self.save_progress()
    
    def reset_current_progress(self):
        """Сбрасывает текущий прогресс до 0"""
        if self.current_progress_type in self.progress_items:
            item = self.progress_items[self.current_progress_type]
            item.current = 0
            
            # Проверяем выполнение квестов при сбросе прогресса
            self.check_quests_for_type(self.current_progress_type)
            
            self.update_progress_display()
            self.save_progress()
    
    def create_quest(self):
        """Создает новый квест"""
        title = self.quest_title_input.text().strip()
        description = self.quest_desc_input.text().strip()
        progress_type = self.quest_type_combo.currentText()
        
        if not title:
            QMessageBox.warning(self, "Ошибка", "Введите название квеста!")
            return
        
        if progress_type not in self.progress_items:
            QMessageBox.warning(self, "Ошибка", "Выберите правильный тип прогресса!")
            return
        
        quest = QuestItem(
            title=title,
            description=description,
            progress_type=progress_type,
            goal=self.quest_goal_input.value(),
            reward=self.quest_reward_input.value(),
            completed=False
        )
        
        self.quests.append(quest)
        self.save_quests()
        
        # Проверяем, возможно квест уже выполнен
        quest.check_completion(self.progress_items)
        
        # Очищаем поля ввода
        self.quest_title_input.clear()
        self.quest_desc_input.clear()
        self.quest_goal_input.setValue(100)
        self.quest_reward_input.setValue(10)
        
        # Обновляем кнопку удаления
        self.delete_quest_btn.setEnabled(True)
        
        QMessageBox.information(self, "Успех", "Квест создан!")
        
        # Показываем квесты в окне Quest
        self.show_quests()
    
    def delete_quest_dialog(self):
        """Диалог удаления квестов"""
        if not self.quests:
            QMessageBox.information(self, "Информация", "Нет квестов для удаления!")
            return
        
        # Создаем диалог выбора квеста для удаления
        dialog = QDialog(self)
        dialog.setWindowTitle("Удаление квеста")
        dialog.setFixedSize(400, 300)
        
        layout = QVBoxLayout(dialog)
        
        label = QLabel("Выберите квест для удаления:")
        layout.addWidget(label)
        
        # Список квестов
        quest_list = QListWidget()
        for quest in self.quests:
            status = "✅" if quest.completed else "⏳"
            item_text = f"{status} {quest.title} ({quest.progress_type})"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, quest.id)
            quest_list.addItem(item)
        
        layout.addWidget(quest_list)
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        delete_btn = QPushButton("Удалить выбранный")
        delete_btn.clicked.connect(lambda: self.delete_selected_quest(quest_list, dialog))
        
        delete_all_btn = QPushButton("Удалить все")
        delete_all_btn.clicked.connect(lambda: self.delete_all_quests(dialog))
        
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(dialog.reject)
        
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(delete_all_btn)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        dialog.exec_()
    
    def delete_selected_quest(self, quest_list, dialog):
        """Удаляет выбранный квест"""
        selected_items = quest_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Ошибка", "Выберите квест для удаления!")
            return
        
        quest_id = selected_items[0].data(Qt.UserRole)
        
        # Находим и удаляем квест
        self.quests = [q for q in self.quests if q.id != quest_id]
        self.save_quests()
        
        # Обновляем кнопку удаления
        self.delete_quest_btn.setEnabled(len(self.quests) > 0)
        
        QMessageBox.information(self, "Успех", "Квест удален!")
        dialog.accept()
        
        # Обновляем отображение квестов
        self.show_quests()
    
    def delete_all_quests(self, dialog):
        """Удаляет все квесты"""
        reply = QMessageBox.question(self, "Подтверждение", 
                                     "Вы уверены, что хотите удалить ВСЕ квесты?",
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.quests = []
            self.save_quests()
            
            # Обновляем кнопку удаления
            self.delete_quest_btn.setEnabled(False)
            
            QMessageBox.information(self, "Успех", "Все квесты удалены!")
            dialog.accept()
            
            # Обновляем отображение квестов
            self.show_quests()
    
    def check_quests_for_type(self, progress_type):
        """Проверяет выполнение квестов для конкретного типа прогресса"""
        changed = False
        for quest in self.quests:
            if quest.progress_type == progress_type and not quest.completed:
                if quest.check_completion(self.progress_items):
                    changed = True
        
        if changed:
            self.save_quests()
    
    def check_all_quests_completion(self):
        """Проверяет выполнение всех квестов"""
        changed = False
        for quest in self.quests:
            if not quest.completed:
                if quest.check_completion(self.progress_items):
                    changed = True
        
        if changed:
            self.save_quests()
    
    def change_theme(self, theme_name):
        """Меняет тему интерфейса"""
        self.current_theme = theme_name
        self.apply_theme(theme_name)
    
    def apply_theme(self, theme_name):
        """Применяет выбранную тему"""
        themes = {
            "dark": {
                "bg": "#0f172a",
                "widget_bg": "#1e293b",
                "border": "#334155",
                "text": "#e2e8f0",
                "accent": "#3b82f6",
                "accent2": "#8b5cf6",
                "success": "#86efac",
                "warning": "#fbbf24",
                "error": "#fca5a5"
            },
            "purple": {
                "bg": "#1e1b2e",
                "widget_bg": "#2d2a42",
                "border": "#4a4566",
                "text": "#e6e6fa",
                "accent": "#9d4edd",
                "accent2": "#c77dff",
                "success": "#80ffdb",
                "warning": "#ff9e00",
                "error": "#ff6b6b"
            },
            "aqua": {
                "bg": "#023047",
                "widget_bg": "#126782",
                "border": "#219ebc",
                "text": "#f1faee",
                "accent": "#8ecae6",
                "accent2": "#00b4d8",
                "success": "#90e0ef",
                "warning": "#ffb703",
                "error": "#fb8500"
            },
            "green": {
                "bg": "#1a2f1a",
                "widget_bg": "#2d4a2d",
                "border": "#3d6b3d",
                "text": "#e8f5e8",
                "accent": "#4caf50",
                "accent2": "#81c784",
                "success": "#a5d6a7",
                "warning": "#ffd54f",
                "error": "#ef9a9a"
            },
            "light": {
                "bg": "#f8f9fa",
                "widget_bg": "#e9ecef",
                "border": "#ced4da",
                "text": "#212529",
                "accent": "#0d6efd",
                "accent2": "#6f42c1",
                "success": "#198754",
                "warning": "#ffc107",
                "error": "#dc3545"
            }
        }
        
        theme = themes.get(theme_name, themes["dark"])
        
        stylesheet = f"""
            QMainWindow {{
                background-color: {theme['bg']};
            }}
            QPushButton {{
                background-color: {theme['widget_bg']};
                color: {theme['text']};
                border: 2px solid {theme['border']};
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                font-weight: bold;
                min-width: 60px;
            }}
            QPushButton:hover {{
                background-color: {theme['border']};
                border-color: {theme['accent']};
            }}
            QPushButton:pressed {{
                background-color: {theme['bg']};
            }}
            QLabel {{
                color: {theme['text']};
                font-family: Arial, sans-serif;
            }}
            QLabel#levelTitle {{
                font-size: 20px;
                font-weight: bold;
                color: {theme['accent']};
                padding-bottom: 5px;
                letter-spacing: 1px;
            }}
            QLabel#levelValue {{
                font-size: 58px;
                font-weight: bold;
                color: {theme['accent2']};
                padding: 15px;
                background-color: rgba({theme['accent'][1:]}, 0.15);
                border-radius: 18px;
                border: 3px solid {theme['accent']};
                margin-top: 5px;
            }}
            QLabel#nextLevelLabel {{
                font-size: 14px;
                color: {theme['border']};
                padding-top: 5px;
            }}
            QLabel#progressNameLabel {{
                font-size: 18px;
                font-weight: bold;
                color: {theme['accent2']};
            }}
            QLabel#currentLabel {{
                font-size: 14px;
                color: {theme['success']};
            }}
            QLabel#percentageLabel {{
                font-size: 14px;
                font-weight: bold;
                color: {theme['warning']};
            }}
            QLabel#remainingLabel {{
                font-size: 14px;
                color: {theme['error']};
            }}
            QProgressBar {{
                border: 2px solid {theme['border']};
                border-radius: 8px;
                background-color: {theme['widget_bg']};
                text-align: center;
                color: {theme['text']};
                font-weight: bold;
                font-size: 12px;
                height: 30px;
            }}
            QProgressBar::chunk {{
                background-color: qlineargradient(
                    spread:pad, x1:0, y1:0, x2:1, y2:0,
                    stop:0 {theme['accent']}, stop:1 {theme['accent2']}
                );
                border-radius: 6px;
            }}
            QTextEdit#contentArea {{
                background-color: {theme['widget_bg']};
                border: 2px solid {theme['border']};
                border-radius: 8px;
                color: {theme['text']};
                font-size: 14px;
                padding: 15px;
                font-family: Arial, sans-serif;
            }}
            QLineEdit, QSpinBox, QDoubleSpinBox {{
                background-color: {theme['widget_bg']};
                border: 2px solid {theme['border']};
                border-radius: 6px;
                color: {theme['text']};
                padding: 6px;
                font-size: 13px;
                selection-background-color: {theme['accent']};
            }}
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
                border-color: {theme['accent']};
            }}
            QComboBox {{
                background-color: {theme['widget_bg']};
                border: 2px solid {theme['border']};
                border-radius: 6px;
                color: {theme['text']};
                padding: 6px;
                font-size: 13px;
                min-width: 100px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid {theme['text']};
            }}
            QComboBox QAbstractItemView {{
                background-color: {theme['widget_bg']};
                border: 2px solid {theme['border']};
                color: {theme['text']};
                selection-background-color: {theme['accent']};
            }}
            QFrame#separator {{
                background-color: {theme['border']};
            }}
            QLabel#themeLabel, QLabel#typeLabel, QLabel#manualLabel, 
            QLabel#goalLabel, QLabel#unitLabel, QLabel#questTitleLabel,
            QLabel#questDescLabel, QLabel#questTypeLabel, QLabel#questGoalLabel,
            QLabel#questRewardLabel {{
                color: {theme['text']};
                font-size: 12px;
            }}
            QLabel#questTitleLabel, QLabel#questDescLabel, QLabel#questTypeLabel,
            QLabel#questGoalLabel, QLabel#questRewardLabel {{
                font-weight: bold;
            }}
        """
        
        self.setStyleSheet(stylesheet)
    
    def show_all_progress(self):
        """Показывает информацию о всех прогрессах"""
        html = "<h2 style='text-align: center;'>All Progress Stats</h2><hr>"
        
        total_exp = sum(p.current for p in self.progress_items.values())
        level, exp_to_next = self.calculate_level(total_exp)
        
        html += f"""
        <div style='text-align: center; margin-bottom: 20px;'>
            <h3>Total Experience: {total_exp} exp</h3>
            <p>Current Level: {level} | Next level in: {exp_to_next} exp</p>
        </div>
        """
        
        for name, item in self.progress_items.items():
            percentage = item.get_percentage()
            color = "#86efac" if percentage >= 75 else "#fbbf24" if percentage >= 50 else "#fca5a5"
            
            html += f"""
            <div style='margin: 12px 0; padding: 10px; border-radius: 8px; border-left: 4px solid {color};'>
                <h3 style='margin: 0; font-size: 16px;'>{name}</h3>
                <p style='margin: 5px 0; font-size: 13px;'>
                    <b>{item.current}/{item.total} {item.unit}</b> ({percentage:.1f}%)<br>
                    Remaining: {item.get_remaining()} {item.unit}
                </p>
            </div>
            """
        
        avg_percentage = sum(p.get_percentage() for p in self.progress_items.values()) / len(self.progress_items)
        status_color = "#86efac" if avg_percentage >= 75 else "#fbbf24" if avg_percentage >= 50 else "#fca5a5"
        
        html += f"""
        <hr>
        <div style='text-align: center; padding: 12px; border-radius: 8px;'>
            <h3 style='margin: 0; font-size: 16px;'>Average Progress: {avg_percentage:.1f}%</h3>
            <p style='margin: 5px 0; font-size: 13px;'>Overall completion status</p>
        </div>
        """
        
        self.centralWidget().findChild(QTextEdit).setHtml(html)
    
    def show_quests(self):
        """Обработчик кнопки Quest - показывает все квесты"""
        # Отмечаем кнопку как активную
        self.quest_btn.setChecked(True)
        self.progress_btn.setChecked(False)
        self.help_btn.setChecked(False)
        
        html = "<h2 style='text-align: center;'>🎯 Quests</h2>"
        
        if not self.quests:
            html += """
            <div style='text-align: center; padding: 30px;'>
                <p style='font-size: 16px;'>No quests created yet. Create your first quest using the form above!</p>
                <p style='font-size: 14px; margin-top: 10px;'>
                    Quests are automatically tracked with your progress. When you reach the goal,<br>
                    the quest will be marked as completed automatically!
                </p>
            </div>
            """
        else:
            # Активные квесты
            active_quests = [q for q in self.quests if not q.completed]
            if active_quests:
                html += "<h3 style='color: #fbbf24;'>Active Quests:</h3>"
                for quest in active_quests:
                    current_progress = quest.get_current_progress(self.progress_items)
                    progress_percent = quest.get_progress_percentage(self.progress_items)
                    
                    html += f"""
                    <div style='margin: 12px 0; padding: 12px; border-radius: 8px; border-left: 4px solid #fbbf24;'>
                        <div style='display: flex; justify-content: space-between; align-items: center;'>
                            <h4 style='margin: 0; color: #fbbf24;'>{quest.title}</h4>
                            <span style='color: #86efac; font-weight: bold;'>+{quest.reward} exp</span>
                        </div>
                        <p style='margin: 8px 0; color: #cbd5e1; font-size: 13px;'>
                            {quest.description}
                        </p>
                        <div style='margin-top: 10px;'>
                            <div style='display: flex; justify-content: space-between; margin-bottom: 5px;'>
                                <span style='color: #cbd5e1; font-size: 12px;'>
                                    Type: <b>{quest.progress_type}</b> | 
                                    Goal: {quest.goal} | 
                                    Current: {current_progress} ({progress_percent:.1f}%)
                                </span>
                                <span style='color: #fbbf24; font-weight: bold;'>{progress_percent:.1f}%</span>
                            </div>
                            <div style='height: 8px; background-color: #334155; border-radius: 4px; overflow: hidden;'>
                                <div style='height: 100%; width: {progress_percent}%; background-color: #fbbf24; border-radius: 4px;'></div>
                            </div>
                            <div style='margin-top: 5px; font-size: 11px; color: #94a3b8;'>
                                Progress updates automatically with {quest.progress_type} progress
                            </div>
                        </div>
                    </div>
                    """
            
            # Завершенные квесты
            completed_quests = [q for q in self.quests if q.completed]
            if completed_quests:
                html += "<h3 style='color: #86efac; margin-top: 25px;'>Completed Quests:</h3>"
                for quest in completed_quests:
                    html += f"""
                    <div style='margin: 10px 0; padding: 10px; border-radius: 8px; border-left: 4px solid #86efac;'>
                        <div style='display: flex; justify-content: space-between; align-items: center;'>
                            <h4 style='margin: 0; color: #86efac;'>✅ {quest.title}</h4>
                            <span style='color: #86efac; font-weight: bold;'>+{quest.reward} exp received</span>
                        </div>
                        <p style='margin: 5px 0; color: #cbd5e1; font-size: 13px;'>
                            {quest.description}
                        </p>
                        <div style='color: #a78bfa; font-size: 12px;'>
                            Type: {quest.progress_type} | Goal: {quest.goal} | Completed automatically at {quest.goal} {self.progress_items[quest.progress_type].unit if quest.progress_type in self.progress_items else ''}
                        </div>
                    </div>
                    """
            
            # Статистика
            total_quests = len(self.quests)
            completed_count = len(completed_quests)
            completion_rate = (completed_count / total_quests * 100) if total_quests > 0 else 0
            
            html += f"""
            <hr style='margin: 25px 0; border-color: #334155;'>
            <div style='text-align: center; padding: 15px; border-radius: 8px; background-color: rgba(59, 130, 246, 0.1);'>
                <h3 style='margin: 0; color: #60a5fa;'>Quest Statistics</h3>
                <div style='display: flex; justify-content: center; gap: 30px; margin-top: 10px;'>
                    <div>
                        <div style='font-size: 24px; font-weight: bold; color: #60a5fa;'>{total_quests}</div>
                        <div style='font-size: 12px; color: #cbd5e1;'>Total Quests</div>
                    </div>
                    <div>
                        <div style='font-size: 24px; font-weight: bold; color: #86efac;'>{completed_count}</div>
                        <div style='font-size: 12px; color: #cbd5e1;'>Completed</div>
                    </div>
                    <div>
                        <div style='font-size: 24px; font-weight: bold; color: #fbbf24;'>{completion_rate:.1f}%</div>
                        <div style='font-size: 12px; color: #cbd5e1;'>Completion Rate</div>
                    </div>
                </div>
                <div style='margin-top: 10px; font-size: 12px; color: #94a3b8;'>
                    Quests automatically complete when you reach their goals
                </div>
            </div>
            """
        
        self.centralWidget().findChild(QTextEdit).setHtml(html)
        
    def show_progress(self):
        """Обработчик кнопки Progress"""
        # Отмечаем кнопку как активную
        self.progress_btn.setChecked(True)
        self.quest_btn.setChecked(False)
        self.help_btn.setChecked(False)
        
        total_exp = sum(p.current for p in self.progress_items.values())
        level, exp_to_next = self.calculate_level(total_exp)
        
        html = f"""
        <h2 style='text-align: center;'>📊 Progress Statistics</h2>
        <div>
            <div style='text-align: center; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
                <h3 style='margin: 0; color: #86efac;'>Level System</h3>
                <p style='margin: 5px 0; color: #cbd5e1;'>
                    Formula: Level increases every 5*2^n experience points<br>
                    Current level: <b>{level}</b><br>
                    Total experience: <b>{total_exp} exp</b><br>
                    Experience to next level: <b>{exp_to_next} exp</b>
                </p>
            </div>
            
            <h3 style='color: #fbbf24;'>Progress Breakdown:</h3>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='background-color: rgba(30, 41, 59, 0.5);'>
                    <th style='padding: 10px; text-align: left; color: #60a5fa;'>Category</th>
                    <th style='padding: 10px; text-align: left; color: #60a5fa;'>Progress</th>
                    <th style='padding: 10px; text-align: left; color: #60a5fa;'>Percentage</th>
                    <th style='padding: 10px; text-align: left; color: #60a5fa;'>Remaining</th>
                </tr>
        """
        
        for name, item in self.progress_items.items():
            percentage = item.get_percentage()
            remaining = item.get_remaining()
            color = "#86efac" if percentage >= 75 else "#fbbf24" if percentage >= 50 else "#fca5a5"
            
            html += f"""
                <tr style='border-bottom: 1px solid rgba(51, 65, 85, 0.5);'>
                    <td style='padding: 10px; color: {color};'><b>{name}</b></td>
                    <td style='padding: 10px; color: #cbd5e1;'>{item.current}/{item.total} {item.unit}</td>
                    <td style='padding: 10px; color: {color};'>{percentage:.1f}%</td>
                    <td style='padding: 10px; color: #cbd5e1;'>{remaining} {item.unit}</td>
                </tr>
            """
        
        html += """
            </table>
            
            <hr style='margin: 20px 0; border-color: rgba(51, 65, 85, 0.5);'>
            
            <div style='padding: 15px; border-radius: 8px;'>
                <h3 style='color: #a78bfa; margin-top: 0;'>📈 Tips:</h3>
                <ul style='color: #cbd5e1; font-size: 14px;'>
                    <li>Use small +/- buttons for quick adjustments</li>
                    <li>Set custom goals for each progress type</li>
                    <li>Create custom quests for specific targets</li>
                    <li>Level up faster by completing multiple quests</li>
                    <li>Track your progress with the detailed statistics</li>
                </ul>
            </div>
        </div>
        """
        
        self.centralWidget().findChild(QTextEdit).setHtml(html)
        
    def show_help(self):
        """Обработчик кнопки Help"""
        # Отмечаем кнопку как активную
        self.help_btn.setChecked(True)
        self.quest_btn.setChecked(False)
        self.progress_btn.setChecked(False)
        
        html = """
        <h2 style='text-align: center;'>❓ Help & Instructions</h2>
        <div style='font-size: 14px;'>
            <h3 style='color: #86efac;'>📊 Progress Tracking:</h3>
            <ul>
                <li><b>Select Progress Type:</b> Choose which category to track (Reading, Training, Learning, Programming)</li>
                <li><b>Adjust Progress:</b> Use small +/- buttons or manual input</li>
                <li><b>Edit Goals:</b> Change target values and units</li>
                <li><b>Reset Progress:</b> Set current progress back to 0</li>
            </ul>
            
            <h3 style='color: #fbbf24;'>🎯 Custom Quests:</h3>
            <ul>
                <li><b>Create Quests:</b> Fill in the form and click "Create Quest"</li>
                <li><b>Auto-completion:</b> Quests automatically complete when you reach their goals</li>
                <li><b>Manual Completion:</b> Use "Complete" button to manually mark quests as done</li>
                <li><b>Quest Types:</b> Quests are linked to specific progress categories</li>
                <li><b>Rewards:</b> Completing quests gives experience points</li>
                <li><b>Delete Quests:</b> Use "Delete Quest" button to remove unwanted quests</li>
            </ul>
            
            <h3 style='color: #a78bfa;
            <ul>
                <li>Level 1: 5 exp</li>
                <li>Level 2: 10 exp (total 15)</li>
                <li>Level 3: 20 exp (total 35)</li>
                <li>Level 4: 40 exp (total 75)</li>
                <li>Level 5: 80 exp (total 155)</li>
            </ul>
            
            <h3 style='color: #fca5a5;'>🎨 Themes:</h3>
            <ul>
                <li><b>Dark:</b> Dark grey colors (default)</li>
                <li><b>Purple:</b> Purple color scheme</li>
                <li><b>Aqua:</b> Aquamarine/blue colors</li>
                <li><b>Green:</b> Green color scheme</li>
                <li><b>Light:</b> Light grey/white colors</li>
            </ul>
            
            <h3 style='color: #60a5fa;'>💾 Data Management:</h3>
            <ul>
                <li><b>Automatic Save:</b> Most changes are saved automatically</li>
                <li><b>Data Files:</b> Progress saved in 'progress_data.json', quests in 'quests_data.json'</li>
                <li><b>Persistent:</b> Data is loaded automatically when you start the application</li>
            </ul>
            
            <hr>
            <div style='text-align: center; padding: 15px; border-radius: 8px; background-color: rgba(59, 130, 246, 0.1);'>
                <p style='color: #86efac; margin: 0;'>💡 Tip: Create daily quests to maintain consistent progress!</p>
                <p style='color: #cbd5e1; margin: 5px 0 0 0; font-size: 12px;'>The application automatically tracks your progress with quests</p>
            </div>
        </div>
        """
        
        self.centralWidget().findChild(QTextEdit).setHtml(html)

def main():
    app = QApplication(sys.argv)
    
    # Установка стиля приложения
    app.setStyle('Fusion')
    
    # Создание и отображение главного окна
    window = GamingInterface()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()