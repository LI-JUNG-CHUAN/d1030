from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ===== 資料庫模型 =====
class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    amount = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<Expense {self.id} - {self.category}>'


# ===== 首頁：列出所有支出 =====
@app.route('/')
def index():
    expenses = Expense.query.order_by(Expense.date.desc()).all()
    total = sum(e.amount for e in expenses)
    return render_template('index.html', expenses=expenses, total=total)


# ===== 新增支出 =====
@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    categories = ['餐飲', '交通', '娛樂', '生活', '其他']
    if request.method == 'POST':
        category = request.form['category']
        description = request.form['description']
        amount = float(request.form['amount'])
        date = request.form['date']

        new_expense = Expense(
            category=category,
            description=description,
            amount=amount,
            date=datetime.strptime(date, '%Y-%m-%d')
        )
        db.session.add(new_expense)
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('add.html', categories=categories)


# ===== 刪除支出 =====
@app.route('/delete/<int:id>')
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    db.session.delete(expense)
    db.session.commit()
    return redirect(url_for('index'))


# ===== 類別報表 =====
@app.route('/report')
def report():
    expenses = Expense.query.all()
    summary = {}
    for e in expenses:
        summary[e.category] = summary.get(e.category, 0) + e.amount
    return render_template('report.html', summary=summary)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
