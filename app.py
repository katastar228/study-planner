import sqlite3
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime

app = Flask(__name__)

DB_NAME = "study.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


# Функция для форматирования даты
def format_date(date_string):
    if date_string:
        date_obj = datetime.strptime(date_string, '%Y-%m-%d')
        return date_obj.strftime('%d.%m.%Y')
    return ''


from datetime import datetime  # Добавьте этот импорт в начало файла, если его нет


@app.route("/")
def index():
    conn = get_connection()
    cursor = conn.cursor()

    # Получаем все задания, сортируем по дедлайну (ближайшие сверху)
    cursor.execute('''
        SELECT id, topic, subject, deadline, status, material_link 
        FROM study_tasks 
        ORDER BY deadline ASC
    ''')
    tasks = cursor.fetchall()
    conn.close()

    # Подсчет статистики
    total = len(tasks)
    not_started = sum(1 for task in tasks if task[4] == 0)
    in_progress = sum(1 for task in tasks if task[4] == 1)
    completed = sum(1 for task in tasks if task[4] == 2)

    # ИСПРАВЛЕНИЕ: Добавляем функцию now в контекст шаблона
    def now():
        return datetime.now()

    return render_template('index.html',
                           tasks=tasks,
                           total=total,
                           not_started=not_started,
                           in_progress=in_progress,
                           completed=completed,
                           format_date=format_date,
                           now=now)  # Добавлено!


@app.route('/add', methods=['POST'])
def add_task():
    topic = request.form.get("topic", "").strip()
    subject = request.form.get("subject", "").strip()
    deadline = request.form.get("deadline", "").strip()
    material_link = request.form.get("material_link", "").strip()

    if topic and subject and deadline:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO study_tasks (topic, subject, deadline, material_link, status) 
            VALUES (?, ?, ?, ?, 0)
        ''', (topic, subject, deadline, material_link))
        conn.commit()
        conn.close()

    return redirect(url_for('index'))


@app.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM study_tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))


@app.route('/update_status/<int:task_id>', methods=['POST'])
def update_status(task_id):
    new_status = request.form.get("status", type=int)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE study_tasks SET status = ? WHERE id = ?", (new_status, task_id))
    conn.commit()
    conn.close()

    return redirect(url_for('index'))


@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        # Обновление задачи
        topic = request.form.get("topic", "").strip()
        subject = request.form.get("subject", "").strip()
        deadline = request.form.get("deadline", "").strip()
        material_link = request.form.get("material_link", "").strip()

        cursor.execute('''
            UPDATE study_tasks 
            SET topic = ?, subject = ?, deadline = ?, material_link = ? 
            WHERE id = ?
        ''', (topic, subject, deadline, material_link, task_id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    else:
        # Получение данных задачи для редактирования
        cursor.execute("SELECT id, topic, subject, deadline, status, material_link FROM study_tasks WHERE id = ?",
                       (task_id,))
        task = cursor.fetchone()
        conn.close()
        return render_template('edit.html', task=task)


if __name__ == "__main__":
    app.run(debug=True)