from flask import Flask, render_template, request, redirect, Response, session
import mysql.connector
import joblib
import csv
from io import StringIO

app = Flask(__name__)
app.secret_key = "spam_detection_secret_key"

model = joblib.load("spam_model.pkl")

spam_keywords = [
    "double your money",
    "win cash",
    "claim your prize",
    "lottery",
    "free iphone",
    "click now",
    "limited opportunity",
    "bank details",
    "account blocked",
    "verify immediately",
    "kyc",
    "earn money",
    "congratulations you won",
    "urgent",
    "reward",
    "cash prize",
    "free entry",
    "selected winner",
    "claim now",
    "update your account",
    "verify your account",
    "atm card blocked",
    "send otp",
    "otp number"
]

def is_rule_spam(message):
    message = message.lower()
    for keyword in spam_keywords:
        if keyword in message:
            return True
    return False


db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="mysql@123",
    database="spam_detector"
)

cursor = db.cursor()


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )

        user = cursor.fetchone()

        if user:
            session['logged_in'] = True
            session['username'] = username
            return redirect('/')
        else:
            error = "Invalid Username or Password"

    return render_template('login.html', error=error)


@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    password = request.form['password']

    try:
        cursor.execute(
            "INSERT INTO users(username,password) VALUES(%s,%s)",
            (username, password)
        )
        db.commit()
        return redirect('/login')
    except:
        return "Username already exists!"


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


@app.route('/', methods=['GET', 'POST'])
def home():
    if not session.get('logged_in'):
        return redirect('/login')

    result = None
    confidence = None
    message = None

    if request.method == 'POST':
        message = request.form['message']

        if is_rule_spam(message):
            prediction = 1
            confidence = 99.0
        else:
            prediction = model.predict([message])[0]

            if hasattr(model, "predict_proba"):
                probability = model.predict_proba([message])[0]
                confidence = round(max(probability) * 100, 2)
            else:
                confidence = 95.0

        if prediction == 1:
            result = "Spam"
        else:
            result = "Not Spam"

        cursor.execute(
            "INSERT INTO messages(message,result) VALUES(%s,%s)",
            (message, result)
        )

        db.commit()

    return render_template(
        'index.html',
        result=result,
        confidence=confidence,
        message=message
    )


@app.route('/history')
def history():
    if not session.get('logged_in'):
        return redirect('/login')

    cursor.execute("""
        SELECT id,message,result,checked_on
        FROM messages
        ORDER BY id DESC
    """)

    data = cursor.fetchall()

    return render_template('history.html', data=data)


@app.route('/download')
def download():
    if not session.get('logged_in'):
        return redirect('/login')

    cursor.execute("""
        SELECT id,message,result,checked_on
        FROM messages
        ORDER BY id DESC
    """)

    data = cursor.fetchall()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["ID", "Message", "Result", "Checked On"])

    for row in data:
        writer.writerow(row)

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=message_history.csv"

    return response


@app.route('/delete/<int:id>')
def delete(id):
    if not session.get('logged_in'):
        return redirect('/login')

    cursor.execute("DELETE FROM messages WHERE id=%s", (id,))
    db.commit()

    return redirect('/history')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if not session.get('logged_in'):
        return redirect('/login')

    if request.method == 'POST':
        updated_message = request.form['message']

        if is_rule_spam(updated_message):
            prediction = 1
        else:
            prediction = model.predict([updated_message])[0]

        if prediction == 1:
            result = "Spam"
        else:
            result = "Not Spam"

        cursor.execute(
            """
            UPDATE messages
            SET message=%s, result=%s
            WHERE id=%s
            """,
            (updated_message, result, id)
        )

        db.commit()
        return redirect('/history')

    cursor.execute("SELECT * FROM messages WHERE id=%s", (id,))
    data = cursor.fetchone()

    return render_template('edit.html', data=data)


@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect('/login')

    cursor.execute("SELECT COUNT(*) FROM messages")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM messages WHERE result='Spam'")
    spam = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM messages WHERE result='Not Spam'")
    notspam = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users")
    users = cursor.fetchone()[0]

    return render_template(
        'dashboard.html',
        total=total,
        spam=spam,
        notspam=notspam,
        users=users
    )


if __name__ == '__main__':
    app.run(debug=True)