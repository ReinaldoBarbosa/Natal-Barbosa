from flask import Flask, request, render_template_string
import random
import smtplib
from email.message import EmailMessage
import os

app = Flask(__name__)

participantes = []

HTML = """
<!DOCTYPE html>
<html>
<body>
<h2>Cadastro de Participante</h2>
<form method="post" action="/adicionar">
  Nome: <input type="text" name="nome"><br>
  Email: <input type="email" name="email"><br>
  <input type="submit" value="Adicionar">
</form>
<form method="post" action="/sortear">
  <input type="submit" value="Sortear">
</form>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/adicionar", methods=["POST"])
def adicionar():
    nome = request.form.get("nome")
    email = request.form.get("email")
    if nome and email:
        participantes.append({"nome": nome, "email": email})
        return f"{nome} adicionado!<br><a href='/'>Voltar</a>"
    return "Preencha todos os campos.<br><a href='/'>Voltar</a>"

@app.route("/sortear", methods=["POST"])
def sortear():
    if len(participantes) < 2:
        return "É necessário pelo menos dois participantes.<br><a href='/'>Voltar</a>"

    nomes = [p["nome"] for p in participantes]
    sorteados = nomes.copy()
    random.shuffle(sorteados)
    for i in range(len(nomes)):
        if nomes[i] == sorteados[i]:
            return sortear()

    resultado = dict(zip(nomes, sorteados))

    # Enviar emails
    remetente = os.environ.get("EMAIL")
    senha = os.environ.get("SENHA")
    for p in participantes:
        msg = EmailMessage()
        msg.set_content(f"Olá {p['nome']}, você tirou {resultado[p['nome']]}")
        msg["Subject"] = "Amigo Secreto"
        msg["From"] = remetente
        msg["To"] = p["email"]
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(remetente, senha)
            smtp.send_message(msg)

    return "Sorteio concluído! E-mails enviados.<br><a href='/'>Voltar</a>"

if __name__ == "__main__":
    app.run()
