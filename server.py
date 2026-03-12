from flask import Flask, jsonify, render_template_string
import qrcode
import io
import base64
import os

app = Flask(__name__)

payment = {"paid": False, "amount": 0}

# Railway URL — замени после деплоя
RAILWAY_URL = os.environ.get("RAILWAY_URL", "https://твой-проект.railway.app")

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Оплата</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: Arial; text-align: center; padding: 40px 20px; background: #f5f5f5; }
        .card { background: white; border-radius: 16px; padding: 40px; max-width: 400px; margin: 0 auto; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }
        h1 { color: #333; margin-bottom: 10px; }
        .amount { font-size: 48px; color: #4CAF50; font-weight: bold; margin: 20px 0; }
        .btn { padding: 18px 40px; font-size: 22px; background: #4CAF50; color: white; border: none; border-radius: 12px; cursor: pointer; width: 100%; margin-top: 20px; }
        .btn:hover { background: #45a049; }
        .btn:disabled { background: #aaa; cursor: not-allowed; }
        #status { margin-top: 20px; font-size: 20px; font-weight: bold; min-height: 30px; }
        .paid { color: #4CAF50; }
        .error { color: #f44336; }
    </style>
</head>
<body>
    <div class="card">
        <h1>💳 Оплата</h1>
        <div class="amount">5 000 сум</div>
        <p style="color:#888">Нажмите кнопку для подтверждения оплаты</p>
        <button class="btn" id="btn" onclick="pay()">Оплатить</button>
        <div id="status"></div>
    </div>
    <script>
        function pay() {
            const btn = document.getElementById('btn');
            const status = document.getElementById('status');
            btn.disabled = true;
            btn.textContent = 'Обработка...';
            fetch('/pay', { method: 'POST' })
            .then(r => r.json())
            .then(d => {
                status.textContent = '✅ ' + d.message;
                status.className = 'paid';
                btn.textContent = 'Оплачено!';
            })
            .catch(() => {
                status.textContent = '❌ Ошибка, попробуйте снова';
                status.className = 'error';
                btn.disabled = false;
                btn.textContent = 'Оплатить';
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/pay', methods=['POST'])
def pay():
    payment["paid"] = True
    payment["amount"] = 5000
    print("✅ Оплата получена! Сумма: 5000 сум")
    return jsonify({"message": "Оплата прошла успешно!"})

@app.route('/status')
def status():
    return jsonify(payment)

@app.route('/reset', methods=['POST'])
def reset():
    payment["paid"] = False
    payment["amount"] = 0
    return jsonify({"message": "reset"})

@app.route('/qr')
def qr():
    url = RAILWAY_URL
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    img_b64 = base64.b64encode(buf.getvalue()).decode()
    return f"""
    <html><body style="text-align:center;font-family:Arial;padding:40px">
    <h2>QR код для оплаты</h2>
    <img src="data:image/png;base64,{img_b64}" style="width:300px">
    <p style="margin-top:20px;color:#888">{url}</p>
    </body></html>
    """

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
