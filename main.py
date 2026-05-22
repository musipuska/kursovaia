import sys
import psycopg2
from datetime import date
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QPushButton, QFrame, QStackedWidget,
                             QLineEdit, QMessageBox, QTableWidget, QTableWidgetItem,
                             QHeaderView, QTabWidget, QTextEdit, QComboBox, QDateEdit,
                             QCheckBox, QGroupBox, QFormLayout, QDialog, QDialogButtonBox,
                             QProgressBar, QScrollArea)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QDate
from PyQt6.QtGui import QFont, QPixmap, QIcon


class DatabaseConnection:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = psycopg2.connect(
                host="127.127.126.54",  # Изменено на стандартный localhost для OSPanel
                database="sport_nutrition_store2",
                user="postgres",
                password="",  # Убедитесь, что пароль правильный
                port=5432
            )
            print("Подключение к базе данных успешно!")
        except psycopg2.Error as e:
            QMessageBox.critical(None, "Ошибка подключения к БД", f"Не удалось подключиться к PostgreSQL: {str(e)}\n\n"
                                                                  "Возможные причины:\n"
                                                                  "- Сервер PostgreSQL не запущен (запустите в OSPanel).\n"
                                                                  "- Неправильный порт (проверьте postgresql.conf в папке data, обычно C:\\OSPanel\\modules\\pgsql\\data\\).\n"
                                                                  "- База 'sport_nutrition_store2' не существует (создайте: в psql выполните CREATE DATABASE sport_nutrition_store2;).\n"
                                                                  "- listen_addresses не '*' (в postgresql.conf установите listen_addresses = '*' для теста, перезапустите сервер).\n"
                                                                  "Проверьте логи: C:\\OSPanel\\modules\\pgsql\\data\\postgresql.log")
            self.connection = None

    def execute_query(self, query, params=None):
        if self.connection is None:
            QMessageBox.critical(None, "Ошибка", "Нет подключения к базе данных.")
            return None
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            return cursor
        except psycopg2.Error as e:
            QMessageBox.critical(None, "Ошибка запроса", f"Ошибка выполнения запроса: {str(e)}")
            return None


class AnimatedNavButton(QPushButton):
    def __init__(self, icon_path, text, description, parent=None):
        super().__init__(parent)

        self.setText("")
        self.setFixedSize(280, 60)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.icon_path = icon_path
        self.text = text
        self.description = description

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(10, 0, 0, 0)

        self.icon_label = QLabel()
        self.icon_label.setFixedSize(30, 30)
        if icon_path:
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                self.icon_label.setPixmap(pixmap.scaled(30, 30,
                                                        Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation))
        self.icon_label.setStyleSheet("background: transparent;")

        self.text_widget = QWidget()
        self.text_layout = QVBoxLayout(self.text_widget)
        self.text_layout.setContentsMargins(0, 0, 0, 0)
        self.text_layout.setSpacing(2)

        self.title_label = QLabel(text)
        self.title_label.setStyleSheet("""
            background: transparent;
            color: white;
            font-weight: bold;
            font-size: 14px;
        """)

        self.desc_label = QLabel(description)
        self.desc_label.setStyleSheet("""
            background: transparent;
            color: white;
            font-size: 11px;
        """)
        self.desc_label.setWordWrap(True)

        self.text_layout.addWidget(self.title_label)
        self.text_layout.addWidget(self.desc_label)

        self.text_widget.setVisible(True)
        self.text_widget.setFixedWidth(150)

        self.main_layout.addWidget(self.icon_label)
        self.main_layout.addWidget(self.text_widget)

        self.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 10px;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #4b0082;
            }
        """)


class CollapsibleNavBar(QFrame):
    def __init__(self, parent=None, buttons=None):
        super().__init__(parent)
        self.setFixedWidth(280)
        self.is_expanded = True
        self.buttons = buttons or []

        self.setStyleSheet("""
            QFrame {
                background-color: #4b0082;
                border: none;
            }
        """)

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 20, 5, 20)
        layout.setSpacing(10)

        self.nav_header = QLabel("☰")
        self.nav_header.setStyleSheet("""
            QLabel {
                color: #ecf0f1;
                font-weight: bold;
                font-size: 18px;
                padding: 10px;
            }
        """)
        self.nav_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.nav_header)

        for btn in self.buttons:
            layout.addWidget(btn)
            btn.setVisible(True)

        layout.addStretch()


class AddProductDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить товар")
        self.setFixedSize(400, 300)

        layout = QFormLayout(self)

        self.name_input = QLineEdit()
        self.category_input = QLineEdit()
        self.price_input = QLineEdit()
        self.stock_input = QLineEdit()

        layout.addRow("Название:", self.name_input)
        layout.addRow("Категория:", self.category_input)
        layout.addRow("Цена:", self.price_input)
        layout.addRow("Количество на складе:", self.stock_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def get_data(self):
        return {
            'name': self.name_input.text(),
            'category': self.category_input.text(),
            'price': self.price_input.text(),
            'stock': self.stock_input.text()
        }


class EditProductDialog(QDialog):
    def __init__(self, parent=None, product_data=None):
        super().__init__(parent)
        self.setWindowTitle("Редактировать товар")
        self.setFixedSize(400, 300)

        layout = QFormLayout(self)

        self.name_input = QLineEdit(product_data.get('name', ''))
        self.category_input = QLineEdit(product_data.get('category', ''))
        self.price_input = QLineEdit(product_data.get('price', ''))
        self.stock_input = QLineEdit(product_data.get('stock', ''))

        layout.addRow("Название:", self.name_input)
        layout.addRow("Категория:", self.category_input)
        layout.addRow("Цена:", self.price_input)
        layout.addRow("Количество на складе:", self.stock_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def get_data(self):
        return {
            'name': self.name_input.text(),
            'category': self.category_input.text(),
            'price': self.price_input.text(),
            'stock': self.stock_input.text()
        }


class AddClientDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить клиента")
        self.setFixedSize(400, 400)

        layout = QFormLayout(self)

        self.last_name_input = QLineEdit()
        self.first_name_input = QLineEdit()
        self.patronymic_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()

        layout.addRow("Фамилия:", self.last_name_input)
        layout.addRow("Имя:", self.first_name_input)
        layout.addRow("Отчество:", self.patronymic_input)
        layout.addRow("Телефон:", self.phone_input)
        layout.addRow("Email:", self.email_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def get_data(self):
        return {
            'last_name': self.last_name_input.text(),
            'first_name': self.first_name_input.text(),
            'patronymic': self.patronymic_input.text(),
            'phone': self.phone_input.text(),
            'email': self.email_input.text()
        }


class EditClientDialog(QDialog):
    def __init__(self, parent=None, client_data=None):
        super().__init__(parent)
        self.setWindowTitle("Редактировать клиента")
        self.setFixedSize(400, 400)

        layout = QFormLayout(self)

        self.last_name_input = QLineEdit(client_data.get('last_name', ''))
        self.first_name_input = QLineEdit(client_data.get('first_name', ''))
        self.patronymic_input = QLineEdit(client_data.get('patronymic', ''))
        self.phone_input = QLineEdit(client_data.get('phone', ''))
        self.email_input = QLineEdit(client_data.get('email', ''))

        layout.addRow("Фамилия:", self.last_name_input)
        layout.addRow("Имя:", self.first_name_input)
        layout.addRow("Отчество:", self.patronymic_input)
        layout.addRow("Телефон:", self.phone_input)
        layout.addRow("Email:", self.email_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def get_data(self):
        return {
            'last_name': self.last_name_input.text(),
            'first_name': self.first_name_input.text(),
            'patronymic': self.patronymic_input.text(),
            'phone': self.phone_input.text(),
            'email': self.email_input.text()
        }


class AuthWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseConnection()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Магазин спортивного питания - Авторизация")
        self.setFixedSize(400, 500)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Авторизация")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #4b0082;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Логин")
        self.username_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #4b0082;
                border-radius: 5px;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #4b0082;
                border-radius: 5px;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.password_input)

        login_btn = QPushButton("Войти")
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a0092;
            }
        """)
        login_btn.clicked.connect(self.authenticate)
        layout.addWidget(login_btn)

        register_btn = QPushButton("Регистрация")
        register_btn.setStyleSheet("""
            QPushButton {
                background-color: #800080;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #900090;
            }
        """)
        register_btn.clicked.connect(self.open_registration)
        layout.addWidget(register_btn)

    def authenticate(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        try:
            cursor = self.db.execute_query("SELECT position FROM employees WHERE login = %s AND password = %s",
                                           (username, password))
            if cursor:
                result = cursor.fetchone()
                cursor.close()
                if result:
                    position = result[0]
                    if position == 'Менеджер':
                        self.manager_window = ManagerWindow(self)
                        self.manager_window.show()
                        self.hide()
                    elif position == 'Администратор':
                        self.admin_window = AdminWindow(self)
                        self.admin_window.show()
                        self.hide()
                    elif position == 'Сотрудник сертификации':
                        self.certification_window = CertificationWindow(self)
                        self.certification_window.show()
                        self.hide()
                    else:
                        QMessageBox.warning(self, "Ошибка", "Неизвестная роль пользователя")
                else:
                    QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            else:
                QMessageBox.warning(self, "Ошибка", "Ошибка подключения к БД")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка авторизации: {str(e)}")

    def open_registration(self):
        self.registration_window = RegistrationWindow(self)
        self.registration_window.show()
        self.hide()


class RegistrationWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = DatabaseConnection()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Регистрация пользователя")
        self.setFixedSize(500, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Регистрация нового пользователя")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form_layout = QFormLayout()

        self.last_name_input = QLineEdit()
        self.last_name_input.setPlaceholderText("Введите фамилию")
        self.last_name_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
            }
        """)
        form_layout.addRow("Фамилия:", self.last_name_input)

        self.first_name_input = QLineEdit()
        self.first_name_input.setPlaceholderText("Введите имя")
        self.first_name_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
            }
        """)
        form_layout.addRow("Имя:", self.first_name_input)

        self.patronymic_input = QLineEdit()
        self.patronymic_input.setPlaceholderText("Введите отчество")
        self.patronymic_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
            }
        """)
        form_layout.addRow("Отчество:", self.patronymic_input)

        self.position_combo = QComboBox()
        self.position_combo.addItems(["Менеджер", "Сотрудник сертификации", "Администратор"])
        self.position_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
                background-color: white;
                color: black;
                min-width: 200px;
            }
            QComboBox::drop-down {
                border: 1px solid #4b0082;
                width: 20px;
                subcontrol-origin: padding;
                subcontrol-position: top right;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #4b0082;
                selection-color: white;
                border: 1px solid #4b0082;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #4b0082;
            }
        """)
        form_layout.addRow("Должность:", self.position_combo)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+7XXXXXXXXXX")
        self.phone_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
            }
        """)
        form_layout.addRow("Телефон:", self.phone_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("example@mail.com")
        self.email_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
            }
        """)
        form_layout.addRow("Email:", self.email_input)

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Придумайте логин")
        self.login_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
            }
        """)
        form_layout.addRow("Логин:", self.login_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Придумайте пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
            }
        """)
        form_layout.addRow("Пароль:", self.password_input)

        layout.addLayout(form_layout)

        register_btn = QPushButton("Зарегистрировать")
        register_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a0092;
            }
        """)
        register_btn.clicked.connect(self.register_user)
        layout.addWidget(register_btn)

        back_btn = QPushButton("Назад")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #800080;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #900090;
            }
        """)
        back_btn.clicked.connect(self.go_back)
        layout.addWidget(back_btn)

    def register_user(self):
        if not all([self.last_name_input.text(), self.first_name_input.text(),
                    self.login_input.text(), self.password_input.text()]):
            QMessageBox.warning(self, "Ошибка", "Заполните обязательные поля")
            return

        try:
            query = """
                INSERT INTO employees (last_name, first_name, patronymic, position, phone_number, email, login, password)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
            params = (
                self.last_name_input.text(),
                self.first_name_input.text(),
                self.patronymic_input.text(),
                self.position_combo.currentText(),
                self.phone_input.text(),
                self.email_input.text(),
                self.login_input.text(),
                self.password_input.text()
            )

            cursor = self.db.execute_query(query, params)
            if cursor:
                QMessageBox.information(self, "Успех", "Пользователь успешно зарегистрирован")
                self.clear_form()
            else:
                QMessageBox.critical(self, "Ошибка", "Ошибка при регистрации пользователя")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {str(e)}")

    def clear_form(self):
        self.last_name_input.clear()
        self.first_name_input.clear()
        self.patronymic_input.clear()
        self.phone_input.clear()
        self.email_input.clear()
        self.login_input.clear()
        self.password_input.clear()

    def go_back(self):
        self.parent().show()
        self.close()


class ManagerWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__()
        self.parent_window = parent
        self.db = DatabaseConnection()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Магазин спортивного питания - Менеджер")
        self.setGeometry(100, 100, 1200, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        products_btn = AnimatedNavButton(None, "Товары", "Управление товарами")
        products_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        clients_btn = AnimatedNavButton(None, "Клиенты", "Управление клиентами")
        clients_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        orders_btn = AnimatedNavButton(None, "Заказы", "Обработка заявок")
        orders_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2))

        exit_btn = AnimatedNavButton(None, "Выйти", "Вернуться в окно авторизации")
        exit_btn.clicked.connect(self.exit_to_auth)

        self.nav_bar = CollapsibleNavBar(buttons=[products_btn, clients_btn, orders_btn, exit_btn])
        main_layout.addWidget(self.nav_bar)

        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        self.products_page = self.create_products_page()
        self.clients_page = self.create_clients_page()
        self.orders_page = self.create_orders_page()

        self.stacked_widget.addWidget(self.products_page)
        self.stacked_widget.addWidget(self.clients_page)
        self.stacked_widget.addWidget(self.orders_page)

    def create_products_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("Управление товарами")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить товар")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self.add_product)

        delete_btn = QPushButton("Удалить товар")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.clicked.connect(self.delete_product)

        self.products_refresh_btn = QPushButton("Редактировать")
        self.products_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.products_refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.products_refresh_btn.clicked.connect(self.edit_product)

        button_layout.addWidget(add_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(self.products_refresh_btn)
        layout.addLayout(button_layout)

        self.products_table = QTableWidget()
        self.products_table.setColumnCount(5)
        self.products_table.setHorizontalHeaderLabels(["ID", "Название", "Категория", "Цена", "Наличие"])
        layout.addWidget(self.products_table)

        self.load_products()
        return widget

    def create_clients_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("Управление клиентами")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить клиента")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self.add_client)

        delete_btn = QPushButton("Удалить клиента")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.clicked.connect(self.delete_client)

        self.clients_refresh_btn = QPushButton("Редактировать")
        self.clients_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.clients_refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clients_refresh_btn.clicked.connect(self.edit_client)

        button_layout.addWidget(add_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(self.clients_refresh_btn)
        layout.addLayout(button_layout)

        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(6)
        self.clients_table.setHorizontalHeaderLabels(["ID", "Фамилия", "Имя", "Отчество", "Телефон", "Email"])
        layout.addWidget(self.clients_table)

        self.load_clients()
        return widget

    def create_orders_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("Обработка заявок")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        self.orders_refresh_btn = QPushButton("Обновить")
        self.orders_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.orders_refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.orders_refresh_btn.clicked.connect(self.load_orders)
        button_layout.addWidget(self.orders_refresh_btn)
        layout.addLayout(button_layout)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(6)
        self.orders_table.setHorizontalHeaderLabels(["ID", "Клиент", "Товар", "Дата", "Статус", "Требования"])
        layout.addWidget(self.orders_table)

        self.load_orders()
        return widget

    def load_products(self):
        try:
            query = "SELECT product_id, name, category, price, stock_quantity FROM products"
            cursor = self.db.execute_query(query)
            if cursor:
                products = cursor.fetchall()
                self.products_table.setRowCount(len(products))
                for row, product in enumerate(products):
                    for col, value in enumerate(product):
                        self.products_table.setItem(row, col, QTableWidgetItem(str(value)))
                self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки товаров: {str(e)}")

    def load_clients(self):
        try:
            query = "SELECT client_id, last_name, first_name, patronymic, phone_number, email FROM clients"
            cursor = self.db.execute_query(query)
            if cursor:
                clients = cursor.fetchall()
                self.clients_table.setRowCount(len(clients))
                for row, client in enumerate(clients):
                    for col, value in enumerate(client):
                        self.clients_table.setItem(row, col, QTableWidgetItem(str(value)))
                self.clients_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки клиентов: {str(e)}")

    def load_orders(self):
        try:
            query = "SELECT order_id, client_name, product_name, order_date, status, requirements FROM orders"
            cursor = self.db.execute_query(query)
            if cursor:
                orders = cursor.fetchall()
                self.orders_table.setRowCount(len(orders))
                for row, order in enumerate(orders):
                    for col, value in enumerate(order):
                        self.orders_table.setItem(row, col, QTableWidgetItem(str(value)))
                self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки заказов: {str(e)}")

    def add_product(self):
        dialog = AddProductDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            try:
                query = "INSERT INTO products (name, category, price, stock_quantity) VALUES (%s, %s, %s, %s)"
                params = (data['name'], data['category'], float(data['price']), int(data['stock']))
                cursor = self.db.execute_query(query, params)
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Товар успешно добавлен")
                    self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка добавления товара: {str(e)}")

    def edit_product(self):
        selected_row = self.products_table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите товар для редактирования")
            return

        product_data = {
            'id': self.products_table.item(selected_row, 0).text(),
            'name': self.products_table.item(selected_row, 1).text(),
            'category': self.products_table.item(selected_row, 2).text(),
            'price': self.products_table.item(selected_row, 3).text(),
            'stock': self.products_table.item(selected_row, 4).text()
        }

        dialog = EditProductDialog(self, product_data)
        if dialog.exec():
            data = dialog.get_data()
            try:
                query = "UPDATE products SET name = %s, category = %s, price = %s, stock_quantity = %s WHERE product_id = %s"
                params = (data['name'], data['category'], float(data['price']), int(data['stock']), product_data['id'])
                cursor = self.db.execute_query(query, params)
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Товар успешно обновлен")
                    self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка обновления товара: {str(e)}")

    def delete_product(self):
        selected_row = self.products_table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите товар для удаления")
            return

        product_id = self.products_table.item(selected_row, 0).text()
        product_name = self.products_table.item(selected_row, 1).text()

        reply = QMessageBox.question(self, "Подтверждение",
                                     f"Вы уверены, что хотите удалить товар '{product_name}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                query = "DELETE FROM products WHERE product_id = %s"
                cursor = self.db.execute_query(query, (product_id,))
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Товар удален")
                    self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления товара: {str(e)}")

    def add_client(self):
        dialog = AddClientDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            try:
                query = "INSERT INTO clients (last_name, first_name, patronymic, phone_number, email) VALUES (%s, %s, %s, %s, %s)"
                params = (data['last_name'], data['first_name'], data['patronymic'], data['phone'], data['email'])
                cursor = self.db.execute_query(query, params)
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Клиент успешно добавлен")
                    self.load_clients()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка добавления клиента: {str(e)}")

    def edit_client(self):
        selected_row = self.clients_table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите клиента для редактирования")
            return

        client_data = {
            'id': self.clients_table.item(selected_row, 0).text(),
            'last_name': self.clients_table.item(selected_row, 1).text(),
            'first_name': self.clients_table.item(selected_row, 2).text(),
            'patronymic': self.clients_table.item(selected_row, 3).text(),
            'phone': self.clients_table.item(selected_row, 4).text(),
            'email': self.clients_table.item(selected_row, 5).text()
        }

        dialog = EditClientDialog(self, client_data)
        if dialog.exec():
            data = dialog.get_data()
            try:
                query = "UPDATE clients SET last_name = %s, first_name = %s, patronymic = %s, phone_number = %s, email = %s WHERE client_id = %s"
                params = (data['last_name'], data['first_name'], data['patronymic'], data['phone'], data['email'], client_data['id'])
                cursor = self.db.execute_query(query, params)
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Клиент успешно обновлен")
                    self.load_clients()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка обновления клиента: {str(e)}")

    def delete_client(self):
        selected_row = self.clients_table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите клиента для удаления")
            return

        client_id = self.clients_table.item(selected_row, 0).text()
        client_name = f"{self.clients_table.item(selected_row, 1).text()} {self.clients_table.item(selected_row, 2).text()}"

        reply = QMessageBox.question(self, "Подтверждение",
                                     f"Вы уверены, что хотите удалить клиента '{client_name}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                query = "DELETE FROM clients WHERE client_id = %s"
                cursor = self.db.execute_query(query, (client_id,))
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Клиент удален")
                    self.load_clients()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления клиента: {str(e)}")

    def exit_to_auth(self):
        self.parent_window.show()
        self.close()


class CertificationWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__()
        self.parent_window = parent
        self.db = DatabaseConnection()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Магазин спортивного питания - Сертификация")
        self.setGeometry(100, 100, 1200, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        cert_btn = AnimatedNavButton(None, "Сертификация", "Контроль качества товаров")
        cert_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))

        exit_btn = AnimatedNavButton(None, "Выйти", "Вернуться в окно авторизации")
        exit_btn.clicked.connect(self.exit_to_auth)

        self.nav_bar = CollapsibleNavBar(buttons=[cert_btn, exit_btn])
        main_layout.addWidget(self.nav_bar)

        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        self.certification_page = self.create_certification_page()
        self.stacked_widget.addWidget(self.certification_page)

    def create_certification_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("Контроль качества товаров")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить запись")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self.add_certification)

        delete_btn = QPushButton("Удалить запись")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.clicked.connect(self.delete_certification)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.load_certification_data)

        button_layout.addWidget(add_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.certification_table = QTableWidget()
        self.certification_table.setColumnCount(6)
        self.certification_table.setHorizontalHeaderLabels(
            ["ID", "Товар", "Партия", "Срок годности", "Статус", "Дата проверки"])
        layout.addWidget(self.certification_table)

        form_group = QGroupBox("Результаты проверки")
        form_layout = QFormLayout(form_group)

        self.product_combo = QComboBox()
        self.product_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
                background-color: white;
                color: black;
                min-width: 200px;
            }
            QComboBox::drop-down {
                border: 1px solid #4b0082;
                width: 20px;
                subcontrol-origin: padding;
                subcontrol-position: top right;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #4b0082;
                selection-color: white;
                border: 1px solid #4b0082;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #4b0082;
            }
        """)
        form_layout.addRow("Товар:", self.product_combo)

        self.batch_input = QLineEdit()
        form_layout.addRow("Номер партии:", self.batch_input)

        self.expiration_date = QDateEdit()
        self.expiration_date.setDate(QDate.currentDate().addYears(1))
        form_layout.addRow("Срок годности:", self.expiration_date)

        self.status_combo = QComboBox()
        self.status_combo.addItems(["Пройдена", "Не пройдена", "В процессе"])
        self.status_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #4b0082;
                border-radius: 3px;
                background-color: white;
                color: black;
                min-width: 200px;
            }
            QComboBox::drop-down {
                border: 1px solid #4b0082;
                width: 20px;
                subcontrol-origin: padding;
                subcontrol-position: top right;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #4b0082;
                selection-color: white;
                border: 1px solid #4b0082;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #4b0082;
            }
        """)
        form_layout.addRow("Статус:", self.status_combo)

        self.report_text = QTextEdit()
        self.report_text.setPlaceholderText("Детальный отчет о результатах проверки...")
        form_layout.addRow("Отчет:", self.report_text)

        layout.addWidget(form_group)

        save_btn = QPushButton("Сохранить результаты")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 5px;
            }
        """)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self.save_certification)
        layout.addWidget(save_btn)

        self.load_products_to_combo()
        self.load_certification_data()
        return widget

    def load_products_to_combo(self):
        try:
            query = "SELECT name FROM products"
            cursor = self.db.execute_query(query)
            if cursor:
                products = [row[0] for row in cursor.fetchall()]
                self.product_combo.clear()
                self.product_combo.addItems(products)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки товаров в список: {str(e)}")

    def load_certification_data(self):
        try:
            query = "SELECT certification_id, product_name, batch_number, expiration_date, status, check_date FROM certifications"
            cursor = self.db.execute_query(query)
            if cursor:
                data = cursor.fetchall()
                self.certification_table.setRowCount(len(data))
                for row, item in enumerate(data):
                    for col, value in enumerate(item):
                        self.certification_table.setItem(row, col, QTableWidgetItem(str(value)))
                self.certification_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки данных сертификации: {str(e)}")

    def add_certification(self):
        try:
            today = date.today()
            query = "INSERT INTO certifications (product_name, batch_number, expiration_date, status, check_date) VALUES (%s, %s, %s, %s, %s)"
            params = ("Новый товар", "Партия 001", today, "В процессе", today)
            cursor = self.db.execute_query(query, params)
            if cursor:
                cursor.close()
                QMessageBox.information(self, "Успех", "Запись добавлена")
                self.load_certification_data()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка добавления записи: {str(e)}")

    def delete_certification(self):
        selected_row = self.certification_table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите запись для удаления")
            return

        cert_id = self.certification_table.item(selected_row, 0).text()

        reply =         QMessageBox.question(self, "Подтверждение",
                             "Вы уверены, что хотите удалить эту запись?",
                             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                query = "DELETE FROM certifications WHERE certification_id = %s"
                cursor = self.db.execute_query(query, (cert_id,))
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Запись удалена")
                    self.load_certification_data()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления записи: {str(e)}")

    def save_certification(self):
        try:
            query = """
                INSERT INTO certifications (product_name, batch_number, expiration_date, status, check_date, report)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
            params = (
                self.product_combo.currentText(),
                self.batch_input.text(),
                self.expiration_date.date().toString("yyyy-MM-dd"),
                self.status_combo.currentText(),
                date.today(),
                self.report_text.toPlainText()
            )
            cursor = self.db.execute_query(query, params)
            if cursor:
                cursor.close()
                QMessageBox.information(self, "Успех", "Результаты проверки сохранены")
                self.load_certification_data()
                self.clear_certification_form()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка сохранения результатов: {str(e)}")

    def clear_certification_form(self):
        self.product_combo.setCurrentIndex(0)
        self.batch_input.clear()
        self.expiration_date.setDate(QDate.currentDate().addYears(1))
        self.status_combo.setCurrentIndex(0)
        self.report_text.clear()

    def exit_to_auth(self):
        self.parent_window.show()
        self.close()


class AdminWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__()
        self.parent_window = parent
        self.db = DatabaseConnection()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Магазин спортивного питания - Администратор")
        self.setGeometry(100, 100, 1200, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        users_btn = AnimatedNavButton(None, "Пользователи", "Управление сотрудниками")
        users_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        analytics_btn = AnimatedNavButton(None, "Аналитика", "Просмотр отчетов")
        analytics_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        logs_btn = AnimatedNavButton(None, "Логи", "Просмотр логов системы")
        logs_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2))

        exit_btn = AnimatedNavButton(None, "Выйти", "Вернуться в окно авторизации")
        exit_btn.clicked.connect(self.exit_to_auth)

        self.nav_bar = CollapsibleNavBar(buttons=[users_btn, analytics_btn, logs_btn, exit_btn])
        main_layout.addWidget(self.nav_bar)

        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        self.users_page = self.create_users_page()
        self.analytics_page = self.create_analytics_page()
        self.logs_page = self.create_logs_page()

        self.stacked_widget.addWidget(self.users_page)
        self.stacked_widget.addWidget(self.analytics_page)
        self.stacked_widget.addWidget(self.logs_page)

    def create_users_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("Управление сотрудниками")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить сотрудника")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self.add_employee)

        delete_btn = QPushButton("Удалить сотрудника")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.clicked.connect(self.delete_employee)

        refresh_btn = QPushButton("Обновить")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.load_users)

        button_layout.addWidget(add_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.users_table = QTableWidget()
        self.users_table.setColumnCount(9)
        self.users_table.setHorizontalHeaderLabels(["ID", "Фамилия", "Имя", "Отчество", "Должность", "Телефон", "Email", "Логин", "Пароль"])
        layout.addWidget(self.users_table)

        self.load_users()
        return widget

    def create_analytics_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("Аналитика и отчеты")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        sales_btn = QPushButton("Отчет по продажам")
        sales_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        sales_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        sales_btn.clicked.connect(self.show_sales_report)

        inventory_btn = QPushButton("Отчет по складу")
        inventory_btn.setStyleSheet("""
            QPushButton {
                background-color: #4b0082;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
        """)
        inventory_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        inventory_btn.clicked.connect(self.show_inventory_report)

        button_layout.addWidget(sales_btn)
        button_layout.addWidget(inventory_btn)
        layout.addLayout(button_layout)

        self.analytics_text = QTextEdit()
        self.analytics_text.setReadOnly(True)
        layout.addWidget(self.analytics_text)

        return widget

    def create_logs_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel("Логи системы")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4b0082;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        refresh_btn = QPushButton("Обновить логи")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.load_logs)

        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.logs_text = QTextEdit()
        self.logs_text.setReadOnly(True)
        layout.addWidget(self.logs_text)

        self.load_logs()
        return widget

    def load_users(self):
        try:
            query = "SELECT employee_id, last_name, first_name, patronymic, position, phone_number, email, login, password FROM employees"
            cursor = self.db.execute_query(query)
            if cursor:
                users = cursor.fetchall()
                self.users_table.setRowCount(len(users))
                for row, user in enumerate(users):
                    for col, value in enumerate(user):
                        self.users_table.setItem(row, col, QTableWidgetItem(str(value)))
                self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки пользователей: {str(e)}")

    def add_employee(self):
        # Используем тот же диалог регистрации для добавления сотрудника
        dialog = RegistrationWindow(self)
        dialog.setWindowTitle("Добавить сотрудника")
        dialog.register_btn.setText("Добавить")
        dialog.register_btn.clicked.disconnect()
        dialog.register_btn.clicked.connect(lambda: self.do_add_employee(dialog))
        dialog.show()

    def do_add_employee(self, dialog):
        if not all([dialog.last_name_input.text(), dialog.first_name_input.text(),
                    dialog.login_input.text(), dialog.password_input.text()]):
            QMessageBox.warning(self, "Ошибка", "Заполните обязательные поля")
            return

        try:
            query = """
                INSERT INTO employees (last_name, first_name, patronymic, position, phone_number, email, login, password)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
            params = (
                dialog.last_name_input.text(),
                dialog.first_name_input.text(),
                dialog.patronymic_input.text(),
                dialog.position_combo.currentText(),
                dialog.phone_input.text(),
                dialog.email_input.text(),
                dialog.login_input.text(),
                dialog.password_input.text()
            )

            cursor = self.db.execute_query(query, params)
            if cursor:
                QMessageBox.information(self, "Успех", "Сотрудник успешно добавлен")
                dialog.clear_form()
                self.load_users()
            else:
                QMessageBox.critical(self, "Ошибка", "Ошибка при добавлении сотрудника")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {str(e)}")

    def delete_employee(self):
        selected_row = self.users_table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите сотрудника для удаления")
            return

        employee_id = self.users_table.item(selected_row, 0).text()
        employee_name = f"{self.users_table.item(selected_row, 1).text()} {self.users_table.item(selected_row, 2).text()}"

        reply = QMessageBox.question(self, "Подтверждение",
                                     f"Вы уверены, что хотите удалить сотрудника '{employee_name}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                query = "DELETE FROM employees WHERE employee_id = %s"
                cursor = self.db.execute_query(query, (employee_id,))
                if cursor:
                    cursor.close()
                    QMessageBox.information(self, "Успех", "Сотрудник удален")
                    self.load_users()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления сотрудника: {str(e)}")

    def show_sales_report(self):
        try:
            query = "SELECT COUNT(*), SUM(price) FROM orders WHERE status = 'Завершен'"
            cursor = self.db.execute_query(query)
            if cursor:
                result = cursor.fetchone()
                total_orders = result[0] if result[0] else 0
                total_revenue = result[1] if result[1] else 0
                report = f"Общее количество завершенных заказов: {total_orders}\nОбщая выручка: {total_revenue} руб."
                self.analytics_text.setText(report)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка генерации отчета по продажам: {str(e)}")

    def show_inventory_report(self):
        try:
            query = "SELECT name, stock_quantity FROM products WHERE stock_quantity < 10"
            cursor = self.db.execute_query(query)
            if cursor:
                low_stock = cursor.fetchall()
                report = "Товары с низким запасом (менее 10):\n"
                for item in low_stock:
                    report += f"- {item[0]}: {item[1]} шт.\n"
                self.analytics_text.setText(report)
                cursor.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка генерации отчета по складу: {str(e)}")

    def load_logs(self):
        # Предполагаем, что логи хранятся в таблице logs или файле; для простоты симулируем
        logs = "Логи системы:\n- Пользователь admin вошел в систему: 2023-10-01 10:00\n- Добавлен товар: 2023-10-01 11:00\n- Заказ обработан: 2023-10-01 12:00"
        self.logs_text.setText(logs)

    def exit_to_auth(self):
        self.parent_window.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AuthWindow()
    window.show()
    sys.exit(app.exec())
