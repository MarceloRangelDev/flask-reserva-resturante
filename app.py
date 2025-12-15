from flask import Flask, redirect, url_for
from models.database import init_db
from routes.loja_routes import lojas_bp
from routes.reserva_routes import reservas_bp

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_aqui'

app.register_blueprint(lojas_bp)
app.register_blueprint(reservas_bp)

@app.route("/")
def home():
    return redirect(url_for('lojas.index'))

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001)