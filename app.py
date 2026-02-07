from flask import Flask, render_template, request, jsonify
from blockchain import ledger

app = Flask(__name__)

transactions = []
BUDGET = 5000

def calculate():
    income = sum(t['amount'] for t in transactions if t['type']=="income")
    expenses = sum(t['amount'] for t in transactions if t['type']=="expense")
    savings = income - expenses

    ratio = savings/income if income>0 else 0

    score = int((ratio*50) + (20 if expenses < income else 0) + min(len(transactions)*2,30))
    score = max(0,min(score,100))

    if score > 70:
        risk = "Low Risk 🟢"
        loan = int(income * 0.5)
    elif score > 40:
        risk = "Medium Risk 🟡"
        loan = int(income * 0.3)
    else:
        risk = "High Risk 🔴"
        loan = int(income * 0.1)

    alert = "Over Budget ⚠️" if expenses > BUDGET else "Within Budget ✅"

    return income, expenses, savings, score, risk, loan, alert

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/add', methods=["POST"])
def add():
    data = request.json
    transactions.append(data)
    ledger.add_block(data)

    income, expenses, savings, score, risk, loan, alert = calculate()

    return jsonify({
        "income": income,
        "expenses": expenses,
        "savings": savings,
        "score": score,
        "risk": risk,
        "loan": loan,
        "alert": alert,
        "history": transactions,
        "blocks": len(ledger.chain)
    })

@app.route('/delete', methods=["POST"])
def delete():
    transactions.pop(request.json["index"])
    income, expenses, savings, score, risk, loan, alert = calculate()

    return jsonify({
        "income": income,
        "expenses": expenses,
        "savings": savings,
        "score": score,
        "risk": risk,
        "loan": loan,
        "alert": alert,
        "history": transactions,
        "blocks": len(ledger.chain)
    })

@app.route('/reset', methods=["POST"])
def reset():
    transactions.clear()
    ledger.chain = ledger.chain[:1]

    return jsonify({
        "income":0,
        "expenses":0,
        "savings":0,
        "score":0,
        "risk":"-",
        "loan":0,
        "alert":"No Data",
        "history":[],
        "blocks":1
    })

@app.route('/blockchain')
def blockchain():
    return jsonify([b.__dict__ for b in ledger.chain])

if __name__=="__main__":
    app.run(debug=True)
