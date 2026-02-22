import sqlite3

DB_NAME = "study.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Создание таблицы для планера учёбы
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,              -- Тема занятия
            subject TEXT NOT NULL,             -- Предмет
            deadline DATE NOT NULL,            -- Дедлайн
            status INTEGER DEFAULT 0,          -- Статус (0 - не начато, 1 - в процессе, 2 - выполнено)
            material_link TEXT,                 -- Ссылка на материал
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print("База данных успешно создана!")


if __name__ == "__main__":
    create_database()