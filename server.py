import os
import json
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pdf_chegada import generate_chegada_pdf
from pdf_triagem import generate_triagem_pdf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIR_CHEGADA = os.path.join(BASE_DIR, "Chegada")
DIR_TRIAGEM = os.path.join(BASE_DIR, "Triagem")

os.makedirs(DIR_CHEGADA, exist_ok=True)
os.makedirs(DIR_TRIAGEM, exist_ok=True)

# Configurações de e-mail (podem ser passadas via variáveis de ambiente)
SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
EMAIL_SENDER = os.environ.get("EMAIL_SENDER", "hospitalremwind@gmail.com")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD", "")
EMAIL_RECIPIENTS = ["hospital.remwind@oceanity.com", "hospitalremwind@gmail.com"]

def enviar_por_email(nome_funcionario, pdf_files):
    if not EMAIL_PASSWORD:
        logging.warning("EMAIL_PASSWORD não configurada no servidor. Pulando envio de e-mail.")
        return False
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_SENDER
        msg['To'] = ", ".join(EMAIL_RECIPIENTS)
        msg['Subject'] = f"[Check-in Rem Wind] Nova Ficha de Saúde — {nome_funcionario}"

        corpo = f"""Prezada Equipe de Saúde & Operações,

Uma nova ficha de saúde foi preenchida a bordo da unidade Rem Wind.

Funcionário: {nome_funcionario}
Data do Envio: Documentos anexados.

Atenciosamente,
Sistema de Triagem Operacional Rem Wind
"""
        msg.attach(MIMEText(corpo, 'plain'))

        for fpath in pdf_files:
            if fpath and os.path.exists(fpath):
                with open(fpath, "rb") as attachment:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename= {os.path.basename(fpath)}"
                )
                msg.attach(part)

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECIPIENTS, msg.as_string())
        server.quit()
        logging.info(f"E-mail com PDFs enviado com sucesso para {EMAIL_RECIPIENTS}")
        return True
    except Exception as e:
        logging.error(f"Erro ao enviar e-mail: {e}")
        return False

class TriagemServerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_GET(self):
        # Redirecionar raiz para index.html se solicitado
        if self.path == "/" or self.path == "":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/submeter":
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)

            try:
                data = json.loads(post_data.decode('utf-8'))
                vai_critica = data.get("atividade_critica", False)
                nome = data.get("nome", "Funcionario")

                # Sempre gera o PDF da Chegada
                p_chegada = generate_chegada_pdf(data, DIR_CHEGADA)

                p_triagem = None
                if vai_critica:
                    # Gera a Ficha de Triagem com campos editáveis
                    p_triagem = generate_triagem_pdf(data, DIR_TRIAGEM)

                # Disparar envio de e-mail em segundo plano
                pdfs = [p_chegada]
                if p_triagem:
                    pdfs.append(p_triagem)
                enviar_por_email(nome, pdfs)

                response_payload = {
                    "status": "success",
                    "mensagem": "Formulário recebido e processado com sucesso!",
                    "funcionario": nome,
                    "chegada_pdf": os.path.basename(p_chegada),
                    "triagem_pdf": os.path.basename(p_triagem) if p_triagem else None
                }

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(response_payload).encode('utf-8'))

            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "erro": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run():
    port = int(os.environ.get("PORT", 8080))
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, TriagemServerHandler)
    print(f"Servidor Triagem_App ativo em http://0.0.0.0:{port}")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
