import os
import re
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors

def sanitize_filename(name):
    clean = re.sub(r'[\\/*?:"<>|]', "", name).strip()
    return clean if clean else "Funcionario"

def generate_triagem_pdf(data, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    nome = data.get("nome", "Funcionario")
    filename = f"Triagem - {sanitize_filename(nome)}.pdf"
    pdf_path = os.path.join(output_dir, filename)

    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4 # 595.27 x 841.89

    margin_x = 30
    content_width = width - (2 * margin_x) # 535.27

    # Cabeçalho Principal (Linha 1)
    c.setFont("Helvetica-Bold", 8)
    c.setLineWidth(1)
    c.rect(margin_x, height - 55, content_width, 35, fill=0)
    c.drawString(margin_x + 5, height - 32, "PE-1PBR-00204 - ORIENTAÇÕES DE SAÚDE OCUPACIONAL PARA ATIVIDADES CRÍTICAS")
    c.setFont("Helvetica", 7.5)
    c.drawString(margin_x + 5, height - 45, "Anexo 1 - Ficha de Triagem (utilizada na impossibilidade de registro imediato no SIS)")

    # Seção 1: Identificação (Linhas 2-5)
    y = height - 55
    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.rect(margin_x, y - 18, content_width, 18, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(margin_x + 5, y - 13, "IDENTIFICAÇÃO DO TRABALHADOR")
    y -= 18

    # Nome Completo
    c.rect(margin_x, y - 20, content_width, 20, fill=0, stroke=1)
    c.drawString(margin_x + 5, y - 14, "NOME COMPLETO:")
    c.setFont("Helvetica", 8.5)
    c.drawString(margin_x + 105, y - 14, str(data.get("nome", "")).upper())
    y -= 20

    # CPF/Matricula e Cargo
    c.rect(margin_x, y - 20, content_width * 0.5, 20, fill=0, stroke=1)
    c.rect(margin_x + (content_width * 0.5), y - 20, content_width * 0.5, 20, fill=0, stroke=1)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(margin_x + 5, y - 14, "CPF/MATRÍCULA:")
    c.drawString(margin_x + (content_width * 0.5) + 5, y - 14, "CARGO/FUNÇÃO:")
    c.setFont("Helvetica", 8)
    c.drawString(margin_x + 95, y - 14, str(data.get("cpf_matricula", "")))
    c.drawString(margin_x + (content_width * 0.5) + 90, y - 14, str(data.get("funcao", "")))
    y -= 20

    # Vínculo Empregado Petrobras / Prestador
    c.rect(margin_x, y - 20, content_width * 0.5, 20, fill=0, stroke=1)
    c.rect(margin_x + (content_width * 0.5), y - 20, content_width * 0.5, 20, fill=0, stroke=1)
    is_petro = data.get("vinculo", "") == "PETROBRAS"
    is_prest = not is_petro
    c.setFont("Helvetica-Bold", 8)
    mark_petro = "X" if is_petro else " "
    mark_prest = "X" if is_prest else " "
    c.drawString(margin_x + 5, y - 14, f"EMPREGADO PETROBRAS ( {mark_petro} ) LOTAÇÃO: {data.get('lotacao', '')}")
    c.drawString(margin_x + (content_width * 0.5) + 5, y - 14, f"PRESTADOR DE SERVIÇO ( {mark_prest} ) EMPRESA: {data.get('empresa', '')}")
    y -= 20

    # Seção 2: Dados da Atividade (Linhas 6-12)
    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.rect(margin_x, y - 18, content_width, 18, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.drawString(margin_x + 5, y - 13, "DADOS DA ATIVIDADE A REALIZAR")
    y -= 18

    # Local e Período
    c.rect(margin_x, y - 20, content_width * 0.5, 20, fill=0, stroke=1)
    c.rect(margin_x + (content_width * 0.5), y - 20, content_width * 0.5, 20, fill=0, stroke=1)
    c.drawString(margin_x + 5, y - 14, "Local da Atividade:")
    c.drawString(margin_x + (content_width * 0.5) + 5, y - 14, "Período:")
    c.setFont("Helvetica", 8)
    c.drawString(margin_x + 95, y - 14, str(data.get("local_atividade", "Rem Wind – CMM Offshore")))
    c.drawString(margin_x + (content_width * 0.5) + 50, y - 14, str(data.get("periodo", data.get("data_embarque", ""))))
    y -= 20

    # Atividade: Altura
    has_altura = "ALTURA" in str(data.get("tipo_atividade", "")).upper()
    has_confinado = "CONFINADO" in str(data.get("tipo_atividade", "")).upper()
    mark_alt = "X" if has_altura else " "
    mark_conf = "X" if has_confinado else " "

    c.rect(margin_x, y - 32, content_width, 32, fill=0, stroke=1)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(margin_x + 5, y - 12, f"TRABALHO EM ALTURA ( {mark_alt} )")
    c.setFont("Helvetica", 6.8)
    c.drawString(margin_x + 5, y - 24, "(Alpinismo industrial e serviços em altura por estruturas móveis/temporárias, montagem de andaimes etc.)")
    y -= 32

    # Atividade: Espaço Confinado
    c.rect(margin_x, y - 32, content_width, 32, fill=0, stroke=1)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(margin_x + 5, y - 12, f"TRABALHO EM ESPAÇO CONFINADO ( {mark_conf} )")
    c.setFont("Helvetica", 6.8)
    c.drawString(margin_x + 5, y - 24, "(Atmosfera IPVS ou situações com medidas especiais para mitigar lesão corporal ou montagem de resgate)")
    y -= 32

    # Informações Adicionais
    c.rect(margin_x, y - 20, content_width, 20, fill=0, stroke=1)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(margin_x + 5, y - 14, "Informações Adicionais:")
    c.setFont("Helvetica", 8)
    c.drawString(margin_x + 110, y - 14, str(data.get("info_adicionais_ativ", "—")))
    y -= 20

    # Seção 3: Registros do Profissional de Saúde (Campos Formulário PDF Editável)
    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.rect(margin_x, y - 18, content_width, 18, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 8)
    c.drawString(margin_x + 5, y - 13, "REGISTROS DO PROFISSIONAL DE SAÚDE (CAMPOS EDITÁVEIS LINHAS 14 A 30)")
    y -= 18

    # Anamnese
    c.rect(margin_x, y - 16, content_width, 16, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#334155"))
    c.drawString(margin_x + 5, y - 12, "ANAMNESE")
    y -= 16

    # 1 - Questão de saúde recente
    c.setFillColor(colors.black)
    c.rect(margin_x, y - 32, content_width, 32, fill=0, stroke=1)
    c.setFont("Helvetica", 7.2)
    c.drawString(margin_x + 5, y - 12, "1 - Relata nos últimos dias/recentemente alguma questão de saúde que possa prejudicar sua capacidade para a atividade?")
    c.drawString(margin_x + 5, y - 23, "    (jejum, desmaio, sonolência, turvação visual, tontura, dor no peito, palpitações, falta de ar, febre, etc.)")
    
    # Campo formulário interativo de texto / check
    form = c.acroForm
    form.textfield(name="anamnese_q1_obs", tooltip="Obs Anamnese Q1",
                   x=margin_x + 360, y=y - 28, width=165, height=18,
                   borderWidth=0.5, borderColor=colors.HexColor("#94a3b8"),
                   value=str(data.get("triagem_q1_obs", "Não ( X ) Sim (   )")))
    y -= 32

    # Informações adicionais anamnese
    c.rect(margin_x, y - 18, content_width, 18, fill=0, stroke=1)
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(margin_x + 5, y - 13, "Informações Adicionais:")
    form.textfield(name="anamnese_adicional", tooltip="Informações Adicionais",
                   x=margin_x + 110, y=y - 16, width=content_width - 115, height=14,
                   borderWidth=0.5, borderColor=colors.HexColor("#94a3b8"),
                   value=str(data.get("triagem_info_adic", "")))
    y -= 18

    # 2 e 3 Medo locais fechados / altura
    c.rect(margin_x, y - 20, content_width, 20, fill=0, stroke=1)
    c.setFont("Helvetica", 7.5)
    c.drawString(margin_x + 5, y - 14, "2 - MEDO DE LOCAIS FECHADOS? (Espaço Confinado)")
    form.textfield(name="medo_confinado", tooltip="Medo Confinado",
                   x=margin_x + 225, y=y - 17, width=80, height=14,
                   borderWidth=0.5, borderColor=colors.HexColor("#94a3b8"),
                   value="NÃO ( X ) SIM ( )" if data.get("medo_fechado") != "SIM" else "NÃO ( ) SIM ( X )")

    c.drawString(margin_x + 315, y - 14, "3 - MEDO DE ALTURA? (Trabalho Altura)")
    form.textfield(name="medo_altura", tooltip="Medo Altura",
                   x=margin_x + 480, y=y - 17, width=50, height=14,
                   borderWidth=0.5, borderColor=colors.HexColor("#94a3b8"),
                   value="NÃO ( X ) SIM ( )" if data.get("medo_altura") != "SIM" else "NÃO ( ) SIM ( X )")
    y -= 20

    # Sinais Vitais / Antropométricos (Linha 19-22)
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(margin_x, y - 16, content_width, 16, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 7.8)
    c.drawString(margin_x + 5, y - 12, "SINAIS VITAIS / ANTROPOMÉTRICOS (Preenchimento pelo Profissional de Saúde)")
    y -= 16

    c.rect(margin_x, y - 24, content_width, 24, fill=0, stroke=1)
    c.setFont("Helvetica", 7.5)
    c.drawString(margin_x + 5, y - 16, "P.A.:")
    form.textfield(name="pa_sistolica", tooltip="PA Sistólica", x=margin_x + 30, y=y - 20, width=35, height=15, borderWidth=0.5, value="")
    c.drawString(margin_x + 68, y - 16, "X")
    form.textfield(name="pa_diastolica", tooltip="PA Diastólica", x=margin_x + 78, y=y - 20, width=35, height=15, borderWidth=0.5, value="")
    c.drawString(margin_x + 115, y - 16, "mmHg")

    c.drawString(margin_x + 155, y - 16, "FC:")
    form.textfield(name="fc_bpm", tooltip="FC bpm", x=margin_x + 175, y=y - 20, width=35, height=15, borderWidth=0.5, value="")
    c.drawString(margin_x + 213, y - 16, "bpm")

    c.drawString(margin_x + 245, y - 16, "FR:")
    form.textfield(name="fr_irpm", tooltip="FR irpm", x=margin_x + 265, y=y - 20, width=35, height=15, borderWidth=0.5, value="")
    c.drawString(margin_x + 303, y - 16, "irpm")

    c.drawString(margin_x + 335, y - 16, "Peso:")
    form.textfield(name="peso_kg", tooltip="Peso kg", x=margin_x + 365, y=y - 20, width=40, height=15, borderWidth=0.5, value="")
    c.drawString(margin_x + 408, y - 16, "kg (Altura)")
    y -= 24

    c.rect(margin_x, y - 22, content_width, 22, fill=0, stroke=1)
    c.drawString(margin_x + 5, y - 15, "TEMP:")
    form.textfield(name="temp_c", tooltip="Temperatura", x=margin_x + 40, y=y - 18, width=35, height=15, borderWidth=0.5, value="36.5")
    c.drawString(margin_x + 78, y - 15, "°C (suspeita febre)")

    c.drawString(margin_x + 200, y - 15, "GLICEMIA CAPILAR:")
    form.textfield(name="glicemia", tooltip="Glicemia mg/dl", x=margin_x + 300, y=y - 18, width=45, height=15, borderWidth=0.5, value="")
    c.drawString(margin_x + 350, y - 15, "mg/dl (se Diabetes)")
    y -= 22

    # Impressões (Linhas 23-26)
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(margin_x, y - 16, content_width, 16, fill=1, stroke=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 7.8)
    c.drawString(margin_x + 5, y - 12, "IMPRESSÕES")
    y -= 16

    impressao_items = [
        ("1 - Dados da anamnese sugerem anormalidade relevante?", "impr_anamnese"),
        ("2 - Sinais vitais fora dos limites delimitados?", "impr_sinais"),
        ("3 - Sinais de ansiedade e/ou alteração psíquica?", "impr_psiquica")
    ]
    for label, f_name in impressao_items:
        c.rect(margin_x, y - 18, content_width, 18, fill=0, stroke=1)
        c.setFont("Helvetica", 7.5)
        c.drawString(margin_x + 5, y - 13, label)
        form.textfield(name=f_name, tooltip=label, x=margin_x + 360, y=y - 16, width=165, height=14, borderWidth=0.5, value="Não ( X ) Sim (   )")
        y -= 18

    # Conclusões Finais (Linhas 28-30)
    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.rect(margin_x, y - 18, content_width, 18, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 8)
    c.drawString(margin_x + 5, y - 13, "CONCLUSÕES FINAIS")
    y -= 18

    c.rect(margin_x, y - 26, content_width, 26, fill=0, stroke=1)
    c.setFont("Helvetica-Bold", 7.8)
    c.drawString(margin_x + 5, y - 17, "LIBERADO EM SAÚDE PARA PARTICIPAR DAS ATIVIDADES CRÍTICAS NESTA ESCALA?")
    form.textfield(name="liberado_status", tooltip="Status Liberação", x=margin_x + 380, y=y - 22, width=145, height=18, borderWidth=0.8, value="SIM ( X )  NÃO (   )")
    y -= 26

    # Data e Assinatura
    c.rect(margin_x, y - 36, content_width, 36, fill=0, stroke=1)
    c.setFont("Helvetica", 7.5)
    c.drawString(margin_x + 5, y - 15, "Data: ____/____/________   Hora: ____:____")
    form.textfield(name="data_hora_liberacao", tooltip="Data e Hora", x=margin_x + 180, y=y - 24, width=110, height=16, borderWidth=0.5, value="")
    c.drawString(margin_x + 310, y - 15, "Assinatura do Profissional de Saúde:")
    form.textfield(name="assinatura_profissional", tooltip="Assinatura Enfermeiro", x=margin_x + 310, y=y - 32, width=215, height=16, borderWidth=0.5, value="")
    y -= 36

    # Observações (Linha 34)
    c.rect(margin_x, y - 28, content_width, 28, fill=0, stroke=1)
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(margin_x + 5, y - 12, "OBSERVAÇÕES:")
    form.textfield(name="observacoes_finais", tooltip="Observações", x=margin_x + 75, y=y - 25, width=content_width - 80, height=20, borderWidth=0.5, value="")

    c.save()
    return pdf_path
