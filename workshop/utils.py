from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from .models import RepairOrder


def generate_order_number():
    now = datetime.now()
    date_part = now.strftime('%Y%m%d')
    time_part = now.strftime('%H%M%S')
    return f"RP-{date_part}-{time_part}"


def generate_repair_act_pdf(order):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20*mm, bottomMargin=20*mm)
    
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=12,
        alignment=TA_CENTER,
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1a1a1a'),
    )
    
    title = Paragraph(f"АКТ ВЫПОЛНЕННЫХ РАБОТ №{order.order_number}", title_style)
    story.append(title)
    story.append(Spacer(1, 10*mm))
    
    info_data = [
        ['Дата приема:', order.created_at.strftime('%d.%m.%Y %H:%M')],
        ['Дата завершения:', order.completed_at.strftime('%d.%m.%Y %H:%M') if order.completed_at else '-'],
        ['Клиент:', order.client.full_name],
        ['Телефон:', order.client.phone],
        ['Техника:', str(order.appliance)],
        ['Проблема:', order.problem_description],
    ]
    
    info_table = Table(info_data, colWidths=[45*mm, 125*mm])
    info_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a1a')),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('RIGHTPADDING', (0, 0), (0, -1), 10),
    ]))
    
    story.append(info_table)
    story.append(Spacer(1, 10*mm))
    
    if order.service_items.exists():
        story.append(Paragraph("ВЫПОЛНЕННЫЕ РАБОТЫ:", title_style))
        story.append(Spacer(1, 5*mm))
        
        service_data = [['№', 'Наименование работы', 'Цена', 'Кол-во', 'Сумма']]
        
        for idx, item in enumerate(order.service_items.all(), 1):
            service_data.append([
                str(idx),
                item.service_type.name,
                f"{item.price:.2f}",
                f"{item.quantity:.2f}",
                f"{item.total_price:.2f}",
            ])
        
        service_table = Table(service_data, colWidths=[10*mm, 90*mm, 25*mm, 20*mm, 25*mm])
        service_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e0e0e0')),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a1a')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        
        story.append(service_table)
        story.append(Spacer(1, 8*mm))
    
    if order.component_items.exists():
        story.append(Paragraph("ИСПОЛЬЗОВАННЫЕ МАТЕРИАЛЫ И КОМПОНЕНТЫ:", title_style))
        story.append(Spacer(1, 5*mm))
        
        component_data = [['№', 'Наименование', 'Цена', 'Кол-во', 'Сумма']]
        
        for idx, item in enumerate(order.component_items.all(), 1):
            component_data.append([
                str(idx),
                item.component.name,
                f"{item.price:.2f}",
                str(item.quantity),
                f"{item.total_price:.2f}",
            ])
        
        component_table = Table(component_data, colWidths=[10*mm, 90*mm, 25*mm, 20*mm, 25*mm])
        component_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e0e0e0')),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a1a')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        
        story.append(component_table)
        story.append(Spacer(1, 8*mm))
    
    total_data = [
        ['ИТОГО К ОПЛАТЕ:', f"{order.total_cost:.2f} руб."]
    ]
    
    total_table = Table(total_data, colWidths=[140*mm, 30*mm])
    total_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e0e0e0')),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a1a')),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#999999')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
    ]))
    
    story.append(total_table)
    story.append(Spacer(1, 15*mm))
    
    if order.master_notes:
        story.append(Paragraph(f"Примечания мастера: {order.master_notes}", normal_style))
        story.append(Spacer(1, 10*mm))
    
    signature_data = [
        ['Мастер: ________________', 'Клиент: ________________'],
    ]
    
    signature_table = Table(signature_data, colWidths=[85*mm, 85*mm])
    signature_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a1a')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    story.append(signature_table)
    
    doc.build(story)
    
    pdf = buffer.getvalue()
    buffer.close()
    
    return pdf
