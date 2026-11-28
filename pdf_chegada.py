import os
import re
import base64
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def sanitize_filename(name):
    clean = re.sub(r'[\\/*?:"<>|]', "", name).strip()
    return clean if clean else "Sem_Nome"

def generate_chegada_pdf(data, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    nome = data.get("nome", "Funcionario")
    filename = f"Chegada - {sanitize_filename(nome)}.pdf"
    pdf_path = os.path.join(output_dir, filename)

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading2'],
        alignment=1,
        fontSize=12,
        leading=14,
        textColor=colors.HexColor('#0f172a'),
        fontName='Helvetica-Bold'
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        alignment=1,
        fontSize=9,
        leading=11,
        textColor=colors.HexColor('#475569'),
        fontName='Helvetica'
    )
    section_style = ParagraphStyle(
        'SectionHead',
        parent=styles['Normal'],
        fontSize=9,
        leading=11,
        textColor=colors.HexColor('#1e3a8a'),
        fontName='Helvetica-Bold'
    )
    cell_style = ParagraphStyle(
        'CellText',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#1e293b')
    )
    cell_bold = ParagraphStyle(
        'CellBold',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#0f172a')
    )

    elements = []

    # Cabeçalho
    elements.append(Paragraph("Formulário de Chegada e Saída da Unidade / Arrival and Departure Form", title_style))
    elements.append(Paragraph("EMBARQUE NA UNIDADE / UNIT EMBARKATION — Rem Wind – CMM Offshore", subtitle_style))
    elements.append(Spacer(1, 10))

    # Tabela 1: Identificação
    id_data = [
        [
            Paragraph("<b>NOME / NAME:</b> " + data.get("nome", ""), cell_style),
            Paragraph("<b>DATA EMBARQUE:</b> " + data.get("data_embarque", ""), cell_style)
        ],
        [
            Paragraph("<b>FUNÇÃO / POSITION:</b> " + data.get("funcao", ""), cell_style),
            Paragraph("<b>EMPRESA / COMPANY:</b> " + data.get("empresa", ""), cell_style)
        ],
        [
            Paragraph("<b>CONTATO ACIDENTE:</b> " + data.get("contato_emergencia", ""), cell_style),
            Paragraph(f"<b>PARENTESCO:</b> {data.get('parentesco', '')} | <b>TEL:</b> {data.get('telefone', '')}", cell_style)
        ]
    ]
    t_id = Table(id_data, colWidths=[320, 200])
    t_id.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor('#94a3b8')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_id)
    elements.append(Spacer(1, 10))

    # Perguntas
    elements.append(Paragraph("<b>AVALIAÇÃO DE SAÚDE NO EMBARQUE</b>", section_style))
    elements.append(Spacer(1, 4))

    perguntas = [
        ("1. Intervenção médica ou odontológica na folga?", data.get("q1", "NÃO"), data.get("q1_det", "")),
        ("2. Uso ou porte de medicamento a bordo?", data.get("q2", "NÃO"), data.get("q2_det", "")),
        ("3. Faz uso de medicamento controlado?", data.get("q3", "NÃO"), data.get("q3_det", "")),
        ("3.1 Se usa controlado, está com receita?", data.get("q3_1", "N/A"), ""),
        ("4. Medicamento de uso contínuo?", data.get("q4", "NÃO"), data.get("q4_det", "")),
        ("5. Quantidade suficiente para escala e prorrogações?", data.get("q5", "SIM"), ""),
        ("6. Possui algum tipo de alergia?", data.get("q6", "NÃO"), data.get("q6_det", "")),
        ("7. Permite tratamento de urgência/emergência a bordo?", data.get("q7", "SIM"), ""),
        ("8. Declaração e responsabilidade das informações?", data.get("q8", "SIM"), "")
    ]

    q_table_data = [[Paragraph("<b>Item / Pergunta</b>", cell_bold), Paragraph("<b>Resposta</b>", cell_bold), Paragraph("<b>Especificação / Detalhes</b>", cell_bold)]]
    for p_label, p_resp, p_det in perguntas:
        resp_color = "#dc2626" if p_resp == "SIM" and p_label.startswith(("1.", "2.", "3.", "6.")) else "#15803d"
        if p_label.startswith("7.") and p_resp == "NÃO":
            resp_color = "#dc2626"
        q_table_data.append([
            Paragraph(p_label, cell_style),
            Paragraph(f"<font color='{resp_color}'><b>{p_resp}</b></font>", cell_style),
            Paragraph(p_det if p_det else "—", cell_style)
        ])

    t_q = Table(q_table_data, colWidths=[240, 60, 220])
    t_q.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
        ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor('#94a3b8')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t_q)
    elements.append(Spacer(1, 10))

    # Assinatura
    sig_data = data.get("assinatura_base64", "")
    sig_flowable = Paragraph("<i>Assinado digitalmente</i>", cell_style)
    if sig_data and "," in sig_data:
        try:
            img_bytes = base64.b64decode(sig_data.split(",")[1])
            sig_flowable = Image(BytesIO(img_bytes), width=140, height=35)
        except Exception:
            pass

    t_sig = Table([
        [
            Paragraph("<b>Assinatura do Empregado:</b>", cell_bold),
            sig_flowable,
            Paragraph("<b>Profissional de Saúde:</b><br/>Enfermeiro(a) de Bordo", cell_style)
        ]
    ], colWidths=[160, 160, 200])
    t_sig.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(t_sig)

    doc.build(elements)
    return pdf_path
