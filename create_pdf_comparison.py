"""
Скрипт для создания PDF файла с сравнением операторов = и LIKE в SQL.

Создает PDF файл comparison_operators.pdf с подробным объяснением различий.
"""

import sys
import os

# Попытка использовать reportlab
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    import platform as sys_platform
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    sys_platform = None


def register_russian_fonts():
    """Регистрирует шрифты с поддержкой кириллицы."""
    import os
    
    # Попытка найти системные шрифты Windows
    if sys_platform and sys_platform.system() == 'Windows':
        # Пробуем зарегистрировать Arial Unicode MS (лучшая поддержка кириллицы)
        arial_unicode = 'C:/Windows/Fonts/ARIALUNI.TTF'
        if os.path.exists(arial_unicode):
            try:
                pdfmetrics.registerFont(TTFont('ArialUnicode', arial_unicode))
                pdfmetrics.registerFont(TTFont('ArialUnicode-Bold', arial_unicode))
                registerFontFamily('ArialUnicode', normal='ArialUnicode', bold='ArialUnicode-Bold')
                return 'ArialUnicode'
            except Exception as e:
                print(f"Ошибка регистрации Arial Unicode: {e}")
        
        # Пробуем зарегистрировать обычный Arial
        arial_normal = 'C:/Windows/Fonts/arial.ttf'
        arial_bold = 'C:/Windows/Fonts/arialbd.ttf'
        
        if os.path.exists(arial_normal):
            try:
                pdfmetrics.registerFont(TTFont('Arial', arial_normal))
                if os.path.exists(arial_bold):
                    pdfmetrics.registerFont(TTFont('Arial-Bold', arial_bold))
                else:
                    pdfmetrics.registerFont(TTFont('Arial-Bold', arial_normal))
                registerFontFamily('Arial', normal='Arial', bold='Arial-Bold')
                return 'Arial'
            except Exception as e:
                print(f"Ошибка регистрации Arial: {e}")
        
        # Пробуем Times New Roman
        times_normal = 'C:/Windows/Fonts/times.ttf'
        times_bold = 'C:/Windows/Fonts/timesbd.ttf'
        
        if os.path.exists(times_normal):
            try:
                pdfmetrics.registerFont(TTFont('Times-Roman', times_normal))
                if os.path.exists(times_bold):
                    pdfmetrics.registerFont(TTFont('Times-Bold', times_bold))
                else:
                    pdfmetrics.registerFont(TTFont('Times-Bold', times_normal))
                registerFontFamily('Times-Roman', normal='Times-Roman', bold='Times-Bold')
                return 'Times-Roman'
            except Exception as e:
                print(f"Ошибка регистрации Times: {e}")
    
    # Если не удалось найти системные шрифты, возвращаем None
    return None


def create_pdf_with_reportlab(filename="comparison_operators.pdf"):
    """Создает PDF используя reportlab."""
    # Регистрируем русские шрифты
    russian_font = register_russian_fonts()
    
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=18)
    
    # Стили
    styles = getSampleStyleSheet()
    
    # Базовый шрифт для русского текста
    base_font = russian_font if russian_font else 'Helvetica'
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName=base_font
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=12,
        spaceBefore=20,
        fontName=base_font
    )
    
    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Code'],
        fontSize=9,
        fontName='Courier',
        leftIndent=20,
        rightIndent=20,
        backColor=colors.HexColor('#f5f5f5'),
        borderColor=colors.HexColor('#cccccc'),
        borderWidth=1,
        borderPadding=10
    )
    
    # Создаем нормальный стиль с русским шрифтом
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=11,
        fontName=base_font,
        leading=14
    )
    
    heading3_style = ParagraphStyle(
        'Heading3Style',
        parent=styles['Heading3'],
        fontSize=12,
        fontName=base_font,
        spaceAfter=8
    )
    
    # Содержимое
    story = []
    
    # Заголовок
    story.append(Paragraph("Сравнение операторов = и LIKE в SQL", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Введение
    story.append(Paragraph("Основные различия", heading_style))
    
    # Таблица сравнения
    data = [
        ['Характеристика', '= (равенство)', 'LIKE (поиск по шаблону)'],
        ['Тип сравнения', 'Точное совпадение', 'Поиск по шаблону'],
        ['Поддержка шаблонов', 'Нет', 'Да (% , _)'],
        ['Производительность', 'Быстрее (индексы)', 'Медленнее (полное сканирование)'],
        ['Регистр', 'Учитывается (зависит от БД)', 'Учитывается (зависит от БД)'],
        ['Использование', 'Точное значение', 'Частичное совпадение'],
    ]
    
    # Определяем правильные имена шрифтов для таблицы
    table_header_font = base_font + '-Bold' if russian_font else 'Helvetica-Bold'
    table_body_font = base_font if russian_font else 'Helvetica'
    
    table = Table(data, colWidths=[2*inch, 2*inch, 2.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), table_header_font),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('FONTNAME', (0, 1), (-1, -1), table_body_font),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.3*inch))
    
    # Оператор =
    story.append(Paragraph("Оператор = (равенство)", heading_style))
    story.append(Paragraph(
        "<b>Оператор =</b> используется для точного сравнения значений. "
        "Он находит только те записи, где значение точно совпадает с указанным.",
        normal_style
    ))
    story.append(Spacer(1, 0.1*inch))
    
    story.append(Paragraph("<b>Характеристики:</b>", heading3_style))
    story.append(Paragraph("• Точное совпадение всего значения", normal_style))
    story.append(Paragraph("• Работает с индексами (быстро)", normal_style))
    story.append(Paragraph("• Подходит для точных значений (ID, коды, точные строки)", normal_style))
    story.append(Spacer(1, 0.1*inch))
    
    story.append(Paragraph("<b>Пример из вашего проекта:</b>", heading3_style))
    code_text = """WHERE LOWER(genre) = LOWER(?)"""
    story.append(Paragraph(f"<font face='Courier'>{code_text}</font>", code_style))
    story.append(Paragraph(
        "Найдет только фильмы с жанром точно \"Drama\". "
        "Не найдет \"Drama | Crime\" или \"Action | Drama\".",
        normal_style
    ))
    story.append(Spacer(1, 0.2*inch))
    
    # Оператор LIKE
    story.append(Paragraph("Оператор LIKE (поиск по шаблону)", heading_style))
    story.append(Paragraph(
        "<b>Оператор LIKE</b> используется для поиска по шаблону с использованием "
        "специальных символов-заполнителей.",
        normal_style
    ))
    story.append(Spacer(1, 0.1*inch))
    
    story.append(Paragraph("<b>Специальные символы:</b>", heading3_style))
    story.append(Paragraph("• <b>%</b> - любая последовательность символов (включая пустую)", normal_style))
    story.append(Paragraph("• <b>_</b> - ровно один символ", normal_style))
    story.append(Spacer(1, 0.1*inch))
    
    story.append(Paragraph("<b>Пример из вашего проекта:</b>", heading3_style))
    code_text2 = """WHERE LOWER(genre) LIKE 'drama |%'
   OR LOWER(genre) LIKE '%| drama |%'
   OR LOWER(genre) LIKE '%| drama'"""
    story.append(Paragraph(f"<font face='Courier'>{code_text2}</font>", code_style))
    story.append(Paragraph(
        "Найдет фильмы с жанром \"Drama\" в любой позиции: "
        "\"Drama\", \"Drama | Crime\", \"Action | Drama | Thriller\", \"Crime | Drama\".",
        normal_style
    ))
    story.append(Spacer(1, 0.2*inch))
    
    # Когда использовать
    story.append(Paragraph("Когда использовать", heading_style))
    
    story.append(Paragraph("<b>Используйте = когда:</b>", heading3_style))
    story.append(Paragraph("• Нужно точное совпадение", normal_style))
    story.append(Paragraph("• Ищете числовые значения (year = 2005)", normal_style))
    story.append(Paragraph("• Ищете точные строки (director = 'Nolan')", normal_style))
    story.append(Paragraph("• Важна производительность", normal_style))
    story.append(Spacer(1, 0.1*inch))
    
    story.append(Paragraph("<b>Используйте LIKE когда:</b>", heading3_style))
    story.append(Paragraph("• Нужен поиск по части строки", normal_style))
    story.append(Paragraph("• Нужны шаблоны (%, _)", normal_style))
    story.append(Paragraph("• Поиск внутри текста ('%drama%')", normal_style))
    story.append(Paragraph("• Нечеткий поиск", normal_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Примеры
    story.append(Paragraph("Примеры использования", heading_style))
    
    examples = [
        ("WHERE year = 2005", "Точное совпадение года"),
        ("WHERE genre = 'Drama'", "Точное совпадение жанра"),
        ("WHERE genre LIKE 'Drama%'", "Жанр начинается с 'Drama'"),
        ("WHERE genre LIKE '%Drama%'", "Жанр содержит 'Drama'"),
        ("WHERE genre LIKE '%Drama'", "Жанр заканчивается на 'Drama'"),
        ("WHERE director LIKE 'Nolan%'", "Режиссер начинается с 'Nolan'"),
    ]
    
    for code, desc in examples:
        story.append(Paragraph(f"<b>Пример:</b> {desc}", normal_style))
        story.append(Paragraph(f"<font face='Courier'>{code}</font>", code_style))
        story.append(Spacer(1, 0.1*inch))
    
    # Производительность
    story.append(PageBreak())
    story.append(Paragraph("Производительность", heading_style))
    story.append(Paragraph(
        "Оператор = обычно быстрее, так как может использовать индексы базы данных. "
        "Оператор LIKE требует полного сканирования таблицы, особенно при использовании "
        "символов % в начале шаблона.",
        styles['Normal']
    ))
    story.append(Spacer(1, 0.1*inch))
    
    story.append(Paragraph("<b>Рекомендации:</b>", styles['Heading3']))
    story.append(Paragraph("• Используйте = для точных значений", styles['Normal']))
    story.append(Paragraph("• LIKE '%text' (с % в начале) медленнее всего", styles['Normal']))
    story.append(Paragraph("• LIKE 'text%' (с % в конце) может использовать индекс", styles['Normal']))
    story.append(Paragraph("• Комбинируйте оба оператора для оптимальной производительности", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # Заключение
    story.append(Paragraph("Заключение", heading_style))
    story.append(Paragraph(
        "В вашем проекте правильная комбинация обоих операторов обеспечивает "
        "и производительность (= для точных совпадений), и гибкость (LIKE для частичных совпадений).",
        normal_style
    ))
    
    # Создание PDF
    doc.build(story)
    print(f"PDF файл успешно создан: {filename}")


def create_html_alternative(filename="comparison_operators.html"):
    """Создает HTML файл как альтернативу (можно открыть в браузере и сохранить как PDF)."""
    html_content = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Сравнение операторов = и LIKE в SQL</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            line-height: 1.6;
            background-color: #fff;
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 15px;
        }
        h3 {
            color: #555;
            margin-top: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        th, td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }
        th {
            background-color: #34495e;
            color: white;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        code {
            background-color: #f5f5f5;
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 2px 6px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }
        pre {
            background-color: #f5f5f5;
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 15px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }
        ul {
            list-style-type: disc;
            margin-left: 30px;
        }
        .info-box {
            background-color: #e8f4f8;
            border-left: 4px solid #3498db;
            padding: 15px;
            margin: 20px 0;
        }
        @media print {
            body {
                max-width: 100%;
            }
        }
    </style>
</head>
<body>
    <h1>Сравнение операторов = и LIKE в SQL</h1>
    
    <h2>Основные различия</h2>
    <table>
        <tr>
            <th>Характеристика</th>
            <th>= (равенство)</th>
            <th>LIKE (поиск по шаблону)</th>
        </tr>
        <tr>
            <td>Тип сравнения</td>
            <td>Точное совпадение</td>
            <td>Поиск по шаблону</td>
        </tr>
        <tr>
            <td>Поддержка шаблонов</td>
            <td>Нет</td>
            <td>Да (% , _)</td>
        </tr>
        <tr>
            <td>Производительность</td>
            <td>Быстрее (индексы)</td>
            <td>Медленнее (полное сканирование)</td>
        </tr>
        <tr>
            <td>Регистр</td>
            <td>Учитывается (зависит от БД)</td>
            <td>Учитывается (зависит от БД)</td>
        </tr>
        <tr>
            <td>Использование</td>
            <td>Точное значение</td>
            <td>Частичное совпадение</td>
        </tr>
    </table>
    
    <h2>Оператор = (равенство)</h2>
    <p><strong>Оператор =</strong> используется для точного сравнения значений. Он находит только те записи, где значение точно совпадает с указанным.</p>
    
    <h3>Характеристики:</h3>
    <ul>
        <li>Точное совпадение всего значения</li>
        <li>Работает с индексами (быстро)</li>
        <li>Подходит для точных значений (ID, коды, точные строки)</li>
    </ul>
    
    <h3>Пример из вашего проекта:</h3>
    <pre>WHERE LOWER(genre) = LOWER(?)</pre>
    <p>Найдет только фильмы с жанром точно "Drama". Не найдет "Drama | Crime" или "Action | Drama".</p>
    
    <h2>Оператор LIKE (поиск по шаблону)</h2>
    <p><strong>Оператор LIKE</strong> используется для поиска по шаблону с использованием специальных символов-заполнителей.</p>
    
    <h3>Специальные символы:</h3>
    <ul>
        <li><strong>%</strong> - любая последовательность символов (включая пустую)</li>
        <li><strong>_</strong> - ровно один символ</li>
    </ul>
    
    <h3>Пример из вашего проекта:</h3>
    <pre>WHERE LOWER(genre) LIKE 'drama |%'
   OR LOWER(genre) LIKE '%| drama |%'
   OR LOWER(genre) LIKE '%| drama'</pre>
    <p>Найдет фильмы с жанром "Drama" в любой позиции: "Drama", "Drama | Crime", "Action | Drama | Thriller", "Crime | Drama".</p>
    
    <h2>Когда использовать</h2>
    
    <h3>Используйте = когда:</h3>
    <ul>
        <li>Нужно точное совпадение</li>
        <li>Ищете числовые значения (year = 2005)</li>
        <li>Ищете точные строки (director = 'Nolan')</li>
        <li>Важна производительность</li>
    </ul>
    
    <h3>Используйте LIKE когда:</h3>
    <ul>
        <li>Нужен поиск по части строки</li>
        <li>Нужны шаблоны (%, _)</li>
        <li>Поиск внутри текста ('%drama%')</li>
        <li>Нечеткий поиск</li>
    </ul>
    
    <h2>Примеры использования</h2>
    <ul>
        <li><strong>WHERE year = 2005</strong> - Точное совпадение года</li>
        <li><strong>WHERE genre = 'Drama'</strong> - Точное совпадение жанра</li>
        <li><strong>WHERE genre LIKE 'Drama%'</strong> - Жанр начинается с 'Drama'</li>
        <li><strong>WHERE genre LIKE '%Drama%'</strong> - Жанр содержит 'Drama'</li>
        <li><strong>WHERE genre LIKE '%Drama'</strong> - Жанр заканчивается на 'Drama'</li>
        <li><strong>WHERE director LIKE 'Nolan%'</strong> - Режиссер начинается с 'Nolan'</li>
    </ul>
    
    <h2>Производительность</h2>
    <div class="info-box">
        <p>Оператор = обычно быстрее, так как может использовать индексы базы данных. Оператор LIKE требует полного сканирования таблицы, особенно при использовании символов % в начале шаблона.</p>
    </div>
    
    <h3>Рекомендации:</h3>
    <ul>
        <li>Используйте = для точных значений</li>
        <li>LIKE '%text' (с % в начале) медленнее всего</li>
        <li>LIKE 'text%' (с % в конце) может использовать индекс</li>
        <li>Комбинируйте оба оператора для оптимальной производительности</li>
    </ul>
    
    <h2>Заключение</h2>
    <p>В вашем проекте правильная комбинация обоих операторов обеспечивает и производительность (= для точных совпадений), и гибкость (LIKE для частичных совпадений).</p>
    
    <div style="margin-top: 50px; padding-top: 20px; border-top: 2px solid #ddd; text-align: center; color: #888;">
        <p>Для сохранения как PDF: откройте этот файл в браузере и используйте функцию "Печать" → "Сохранить как PDF"</p>
    </div>
</body>
</html>
"""
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"HTML файл создан: {filename}")
    print("  Откройте его в браузере и сохраните как PDF (Ctrl+P -> Сохранить как PDF)")


def main():
    """Основная функция."""
    if REPORTLAB_AVAILABLE:
        try:
            create_pdf_with_reportlab("comparison_operators.pdf")
        except Exception as e:
            print(f"Ошибка при создании PDF: {e}")
            print("\nСоздаю HTML альтернативу...")
            create_html_alternative()
    else:
        print("Библиотека reportlab не установлена.")
        print("Создаю HTML файл, который можно открыть в браузере и сохранить как PDF...")
        print("\nДля установки reportlab используйте: pip install reportlab")
        print()
        create_html_alternative()


if __name__ == "__main__":
    main()