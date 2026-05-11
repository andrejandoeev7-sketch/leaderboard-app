import requests
import sqlite3
import time
from flask import Flask, render_template_string

app = Flask(__name__)

# Настройки
UPDATE_INTERVAL = 10# 30 минут в секундах
LAST_UPDATE = 0
DATA_SOURCE_URL = 'https://agent-6a00798b2ddfc9f5624--glittery-blini-fc9ca1.netlify.app/api/leaderboard'  # замените на ваш URL

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Таблица лидеров</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        tr:nth-child(even) { background-color: #f9f9f9; }
    </style>
</head>
<body>
    <h1>Таблица лидеров (автообновление каждые 30 мин)</h1>
    <table>
        <thead>
            <tr>
                <th>Ранг</th>
                <th>Имя</th>
                <th>Побед</th>
                <th>Поражений</th>
                <th>Процент побед</th>
            </tr>
        </thead>
        <tbody>
            {% for row in data %}
            <tr>
                <td>{{ row.rank }}</td>
                <td>{{ row.name }}</td>
                <td>{{ row.wins }}</td>
                <td>{{ row.losses }}</td>
                <td>{{ row.win_rate }}%</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
</body>
</html>
'''

def update_database():
    """Обновляет данные из внешнего источника в БД"""
    try:
        response = requests.get(DATA_SOURCE_URL, timeout=10)
        if response.status_code != 200:
            print(f"Ошибка HTTP: {response.status_code}")
            return False

        data = response.json()

        conn = sqlite3.connect('leaderboard.db')
        cursor = conn.cursor()

        # Создаём таблицу, если её нет
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leaderboard (
                rank INTEGER,
                name TEXT,
                wins INTEGER,
                losses INTEGER
            )
        ''')

        # Очищаем таблицу
        cursor.execute('DELETE FROM leaderboard')

        # Добавляем новые данные
        for index, player in enumerate(data, start=1):
            cursor.execute(
                'INSERT INTO leaderboard (rank, name, wins, losses) VALUES (?, ?, ?, ?)',
                (index, player['username'], player['wins'], player['losses'])
            )

        conn.commit()
        conn.close()
        print("Данные успешно обновлены!")
        return True
    except Exception as e:
        print(f"Ошибка обновления: {e}")
        return False

def should_update():
    """Проверяет, нужно ли обновить данные"""
    global LAST_UPDATE
    current_time = time.time()
    if current_time - LAST_UPDATE >= UPDATE_INTERVAL:
        LAST_UPDATE = current_time
        return True
    return False

@app.route('/')
def leaderboard():
    # Обновляем данные, если прошло достаточно времени
    if should_update():
        update_database()

    # Читаем данные из БД
    conn = sqlite3.connect('leaderboard.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leaderboard ORDER BY rank")
    rows = cursor.fetchall()
    data_with_winrate = []
    for row in rows:
        wins = row[2]
        losses = row[3]
        win_rate = (wins / (wins + losses) * 100) if (wins + losses) > 0 else 0
        data_with_winrate.append({
            'rank': row[0],
            'name': row[1],
            'wins': row[2],
            'losses': row[3],
            'win_rate': round(win_rate, 1)
        })
    conn.close()
    return render_template_string(HTML_TEMPLATE, data=data_with_winrate)

if __name__ == '__main__':
    app.run(debug=True)

