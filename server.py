import os
import json
import logging
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pdf_chegada import generate_chegada_pdf
from pdf_triagem import generate_triagem_pdf

BASE_DIR = r"C:\Users\hospital.cmm\Desktop\Triagem_App"
DIR_CHEGADA = os.path.join(BASE_DIR, "Chegada")
DIR_TRIAGEM = os.path.join(BASE_DIR, "Triagem")

class TriagemServerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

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

def run(port=8080):
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, TriagemServerHandler)
    print(f"Servidor Triagem_App ativo em http://127.0.0.1:{port}")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
