from flask import Flask, render_template, request, redirect, url_for, session
import csv
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import os
import matplotlib.pyplot as plt
from io import BytesIO
import base64

app = Flask(__name__)
app.secret_key = 'supersecretkey'

CSV_FILE = 'fitness_data.csv'
USER_FILE = 'users.csv'

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))

    data = []
    try:
        with open(CSV_FILE, mode='r') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) == 3:
                    date_formatted = datetime.strptime(row[0], '%Y-%m-%d').strftime('%d-%m-%Y')
                    data.append({'date': date_formatted, 'steps': row[1], 'calories': row[2]})
    except FileNotFoundError:
        pass

    return render_template('index.html', data=data)

@app.route('/add', methods=['POST'])
def add():
    date = request.form['date']
    steps = request.form['steps']
    if date and steps:
        try:
            formatted_date = datetime.strptime(date, '%Y-%m-%d').strftime('%Y-%m-%d')
            calories = round(int(steps) * 0.04, 2)  # auto-calculation
            rows = []
            if os.path.exists(CSV_FILE):
                with open(CSV_FILE, mode='r') as file:
                    rows = [row for row in csv.reader(file)]
            with open(CSV_FILE, mode='w', newline='') as file:
                writer = csv.writer(file)
                updated = False
                for row in rows:
                    if row[0] == formatted_date:
                        writer.writerow([formatted_date, steps, calories])
                        updated = True
                    else:
                        writer.writerow(row)
                if not updated:
                    writer.writerow([formatted_date, steps, calories])
        except ValueError:
            return "Invalid data format."
    return redirect(url_for('index'))


@app.route('/edit/<date>', methods=['GET'])
def edit(date):
    if 'username' not in session:
        return redirect(url_for('login'))

    formatted_date = datetime.strptime(date, '%d-%m-%Y').strftime('%Y-%m-%d')
    with open(CSV_FILE, mode='r') as file:
        rows = list(csv.reader(file))
        for row in rows:
            if row[0] == formatted_date:
                return render_template('edit.html', date=date, steps=row[1], calories=row[2])

    return redirect(url_for('index'))

@app.route('/update', methods=['POST'])
def update():
    if 'username' not in session:
        return redirect(url_for('login'))

    date = request.form['date']
    steps = request.form['steps']
    calories = str(round(int(steps) * 0.04, 2))

    formatted_date = datetime.strptime(date, '%d-%m-%Y').strftime('%Y-%m-%d')
    rows = []
    with open(CSV_FILE, mode='r') as file:
        rows = list(csv.reader(file))

    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        for row in rows:
            if row[0] == formatted_date:
                writer.writerow([formatted_date, steps, calories])
            else:
                writer.writerow(row)

    return redirect(url_for('index'))

@app.route('/clear', methods=['POST'])
def clear():
    open(CSV_FILE, 'w').close()
    return redirect(url_for('index'))

@app.route('/chart')
def chart():
    if 'username' not in session:
        return redirect(url_for('login'))

    data = []
    try:
        with open(CSV_FILE, mode='r') as file:
            reader = csv.reader(file)
            data = [row for row in reader if len(row) >= 2]
    except FileNotFoundError:
        return render_template("chart.html", graph_url=None)

    if data:
        dates = [datetime.strptime(row[0], '%Y-%m-%d').strftime('%d-%m-%Y') for row in data]
        steps = [int(row[1]) for row in data]

        plt.figure(figsize=(10, 5))
        plt.bar(dates, steps, color='#6fb1fc')
        plt.xlabel('Date')
        plt.ylabel('Steps')
        plt.title('Steps per Day')
        plt.xticks(rotation=45)
        plt.tight_layout()

        img = BytesIO()
        plt.savefig(img, format='png')
        img.seek(0)
        graph_url = base64.b64encode(img.getvalue()).decode()
        plt.close()

        return render_template('chart.html', graph_url=graph_url)

    return render_template("chart.html", graph_url=None)

@app.route('/workouts')
def workouts():
    workouts_data = [
        {"name": "Running", "calories_per_min": 10, "image": "running.jpg", "description": "Burn calories fast with running!"},
        {"name": "Cycling", "calories_per_min": 8, "image": "cycling.jpg", "description": "Great for legs and cardio."},
        {"name": "Jump Rope", "calories_per_min": 12, "image": "jumprope.jpg", "description": "High-intensity cardio booster."},
        {"name": "Swimming", "calories_per_min": 9, "image": "swimming.jpg", "description": "Full-body low-impact workout."},
        {"name": "Yoga", "calories_per_min": 4, "image": "yoga.jpg", "description": "Enhances flexibility and mindfulness."},
        {"name": "Weightlifting", "calories_per_min": 6, "image": "weightlifting.jpg", "description": "Build muscle and burn fat."},
        {"name": "Treadmill", "calories_per_min": 10, "image": "treadmill.jpg", "description": "Indoor cardio with speed control."},
        {"name": "Elliptical Trainer", "calories_per_min": 8, "image": "elliptical.jpg", "description": "Low impact full-body workout."},
        {"name": "Rowing Machine", "calories_per_min": 9, "image": "rowing.jpg", "description": "Works your whole body."},
        {"name": "Stair Climber", "calories_per_min": 8, "image": "stairclimber.jpg", "description": "Intense cardio and leg day!"}
    ]
    return render_template('workouts.html', workouts=workouts_data)

@app.route('/weight-loss')
def weight_loss():
    recipes = [
        {"name": "Oatmeal with Berries", "image": "oatmeal.jpg", "description": "A nutritious and fiber-rich breakfast packed with antioxidants."},
        {"name": "Grilled Chicken Salad", "image": "salad.jpg", "description": "A lean protein-rich lunch to support weight loss."},
        {"name": "Smoothie", "image": "smoothie.jpg", "description": "Low-calorie, high-fiber veggies with olive oil."},
        {"name": "Quinoa Bowl", "image": "quinoa.jpg", "description": "A complete protein meal with greens and beans."},
        {"name": "Sprouts Salad", "image": "sprouts.jpg", "description": "Packed with fiber and protein, it helps burn fat and improves digestion."},
        {"name": "Moongdal Soup", "image": "soup.jpg", "description": "Light,Filling and easy to digest- Perfect for dinner while losing weight."}
    ]
    return render_template('weight_loss.html', recipes=recipes)

@app.route('/weight-gain')
def weight_gain():
    recipes = [
        {"name": "Peanut Butter Banana Smoothie", "image": "smoothie_gain.jpg", "description": "Packed with healthy fats, protein, and carbs for healthy weight gain."},
        {"name": "Chicken and Rice Bowl", "image": "chicken_rice.jpg", "description": "High-protein meal perfect for gaining weight."},
        {"name": "Avocado Toast with Egg", "image": "avocado_eggs.jpg", "description": "Rich in calories, healthy fats, and flavor."},
        {"name": "Nuts and Dried Fruit Mix", "image": "trail_mix.jpg", "description": "Easy to carry, dense calorie snack combo."},
        {"name": "Granola with Yogurt and Honey", "image": "honey.jpg", "description": "Loaded with good carbs and fats-delicious."},
        {"name": "Sweet corn with Butter", "image": "corn.jpg", "description": "A tasty and high calorie snack, rich in flavor."}
    ]
    return render_template('weight_gain.html', recipes=recipes)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        with open(USER_FILE, mode='r') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) == 2 and row[0] == username and check_password_hash(row[1], password):
                    session['username'] = username
                    return redirect(url_for('index'))
        return render_template('login.html', error='Invalid username or password')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)
        with open(USER_FILE, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([username, hashed_pw])
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))
@app.route('/bmi', methods=['GET', 'POST'])
def bmi():
    bmi = category = None
    if request.method == 'POST':
        feet = int(request.form['feet'])
        inches = int(request.form['inches'])
        weight = float(request.form['weight'])
        height_m = ((feet * 12) + inches) * 0.0254
        bmi = round(weight / (height_m ** 2), 1)

        if bmi < 18.5:
            category = "Underweight"
        elif 18.5 <= bmi < 25:
            category = "Normal weight"
        elif 25 <= bmi < 30:
            category = "Overweight"
        else:
            category = "Obese"

    return render_template('bmi.html', bmi=bmi, category=category)


if __name__ == '__main__':
    app.run(debug=True)




