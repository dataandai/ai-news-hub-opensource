"""
PDF Generator for Article Export

Generates professional PDF documents from articles with:
- Title and metadata
- English content only
- Watermark
- AI generation notice
- References section
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from io import BytesIO
from datetime import datetime
import re
import textwrap


class WatermarkCanvas(canvas.Canvas):
    """Custom canvas that adds watermark to every page"""
    
    def __init__(self, *args, **kwargs):
        self.watermark_text = kwargs.pop('watermark_text', 'AI GENERATED CONTENT')
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._add_watermark()
        canvas.Canvas.showPage(self)

    def _add_watermark(self):
        """Add diagonal watermark text"""
        self.saveState()
        self.setFont('Helvetica-Bold', 60)
        self.setFillColor(colors.Color(0.9, 0.9, 0.9, alpha=0.3))
        
        # Center of page
        width, height = A4
        self.translate(width / 2, height / 2)
        self.rotate(45)
        
        # Draw watermark text
        self.drawCentredString(0, 0, self.watermark_text)
        
        self.restoreState()

    def save(self):
        canvas.Canvas.save(self)


def create_article_pdf(
    article_title: str,
    article_content: str,
    agent_name: str,
    category: str,
    source: str,
    references: list[str],
    timestamp: str,
    article_id: int
) -> BytesIO:
    """
    Generate a PDF document for an article.
    
    Args:
        article_title: The article headline
        article_content: The full article text (English only)
        agent_name: The AI agent that generated the article
        category: Article category
        source: Original source
        references: List of reference URLs
        timestamp: Publication timestamp
        article_id: Article database ID
        
    Returns:
        BytesIO buffer containing the PDF
    """
    
    buffer = BytesIO()
    
    # Create document with watermark canvas
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2.5*cm,
        bottomMargin=2.5*cm
    )
    
    # Get base styles and customize
    styles = getSampleStyleSheet()
    
    # Custom styles
    styles.add(ParagraphStyle(
        name='ArticleTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=20,
        textColor=colors.HexColor('#1a1a2e'),
        fontName='Helvetica-Bold',
        leading=28
    ))
    
    styles.add(ParagraphStyle(
        name='AINotice',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#e74c3c'),
        backColor=colors.HexColor('#fdf2f2'),
        borderPadding=10,
        spaceAfter=15,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='MetaInfo',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#666666'),
        spaceAfter=5,
        fontName='Helvetica-Oblique'
    ))
    
    styles.add(ParagraphStyle(
        name='ContentBody',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#2c2c2c'),
        alignment=TA_JUSTIFY,
        spaceAfter=12,
        leading=16,
        fontName='Helvetica'
    ))
    
    styles.add(ParagraphStyle(
        name='SectionHeader',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1a1a2e'),
        spaceBefore=20,
        spaceAfter=10,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='ReferenceItem',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#0066cc'),
        leftIndent=15,
        spaceAfter=5,
        fontName='Helvetica'
    ))
    
    styles.add(ParagraphStyle(
        name='Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#999999'),
        alignment=TA_CENTER,
        spaceBefore=30
    ))
    
    # Build document content
    story = []
    
    # Header with logo placeholder and title
    story.append(Paragraph(
        "🤖 The AI News Hub | theainewshub.com",
        ParagraphStyle(
            name='Header',
            fontSize=12,
            textColor=colors.HexColor('#00d4aa'),
            fontName='Helvetica-Bold',
            alignment=TA_CENTER,
            spaceAfter=20
        )
    ))
    
    # AI Generated Content Warning Box
    ai_notice = f"""
    ⚠️ AI GENERATED CONTENT ⚠️<br/>
    This article was automatically generated by the <b>{escape_html(agent_name)}</b> AI agent.<br/>
    Content should be verified against original sources before citation.
    """
    story.append(Paragraph(ai_notice, styles['AINotice']))
    story.append(Spacer(1, 10))
    
    # Article Title
    story.append(Paragraph(escape_html(article_title), styles['ArticleTitle']))
    
    # Meta Information
    meta_info = [
        f"<b>Category:</b> {escape_html(category)}",
        f"<b>Source:</b> {escape_html(source)}",
        f"<b>Generated by:</b> {escape_html(agent_name)} Agent",
        f"<b>Published:</b> {escape_html(timestamp)}",
        f"<b>Article ID:</b> #{article_id}"
    ]
    
    for info in meta_info:
        story.append(Paragraph(info, styles['MetaInfo']))
    
    story.append(Spacer(1, 20))
    
    # Horizontal line
    story.append(Table(
        [['']], 
        colWidths=[16*cm],
        style=TableStyle([
            ('LINEABOVE', (0, 0), (-1, 0), 1, colors.HexColor('#e0e0e0'))
        ])
    ))
    
    story.append(Spacer(1, 20))
    
    # Article Content
    story.append(Paragraph("Article Content (English Original)", styles['SectionHeader']))
    
    # Split content into paragraphs and process
    paragraphs = article_content.split('\n\n')
    for para in paragraphs:
        para = para.strip()
        if para:
            # Check if it's a heading (starts with ##)
            if para.startswith('## '):
                heading = para.replace('## ', '').strip()
                story.append(Paragraph(escape_html(heading), styles['SectionHeader']))
            elif para.startswith('# '):
                heading = para.replace('# ', '').strip()
                story.append(Paragraph(escape_html(heading), styles['SectionHeader']))
            elif para.startswith('- ') or para.startswith('* '):
                # Bullet point
                bullet_text = para[2:].strip()
                story.append(Paragraph(f"• {escape_html(bullet_text)}", styles['ContentBody']))
            else:
                # Clean markdown formatting
                clean_para = clean_markdown(para)
                story.append(Paragraph(escape_html(clean_para), styles['ContentBody']))
    
    story.append(Spacer(1, 20))
    
    # References Section
    if references and len(references) > 0:
        story.append(Paragraph("References", styles['SectionHeader']))
        
        for i, ref in enumerate(references, 1):
            ref = ref.strip()
            if ref and ref.startswith('http'):
                # Truncate long URLs for display
                display_url = ref[:80] + '...' if len(ref) > 80 else ref
                story.append(Paragraph(
                    f"[{i}] <link href='{escape_html(ref)}'>{escape_html(display_url)}</link>",
                    styles['ReferenceItem']
                ))
    
    story.append(Spacer(1, 30))
    
    # Footer disclaimer
    footer_text = f"""
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━<br/><br/>
    <b>DISCLAIMER</b><br/>
    This document was automatically generated by The AI News Hub system.<br/>
    Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}<br/>
    System: The AI News Hub | Powered by CrewAI Agentic Framework<br/>
    Author Agent: {escape_html(agent_name)}<br/><br/>
    <i>The content herein is AI-generated and should be verified against primary sources.</i><br/>
    © {datetime.now().year} The AI News Hub - All Rights Reserved
    """
    story.append(Paragraph(footer_text, styles['Footer']))
    
    # Build PDF with watermark
    def add_watermark_to_page(canvas_obj, doc_obj):
        """Add watermark and page number to each page"""
        canvas_obj.saveState()
        
        # Watermark
        canvas_obj.setFont('Helvetica-Bold', 50)
        canvas_obj.setFillColor(colors.Color(0.85, 0.85, 0.85, alpha=0.25))
        width, height = A4
        canvas_obj.translate(width / 2, height / 2)
        canvas_obj.rotate(45)
        canvas_obj.drawCentredString(0, 0, "AI GENERATED")
        
        canvas_obj.restoreState()
        
        # Page number
        canvas_obj.saveState()
        canvas_obj.setFont('Helvetica', 8)
        canvas_obj.setFillColor(colors.HexColor('#999999'))
        page_num = canvas_obj.getPageNumber()
        canvas_obj.drawCentredString(width / 2, 1.5 * cm, f"Page {page_num}")
        canvas_obj.restoreState()
    
    doc.build(story, onFirstPage=add_watermark_to_page, onLaterPages=add_watermark_to_page)
    
    buffer.seek(0)
    return buffer


def escape_html(text: str) -> str:
    """Escape HTML special characters"""
    if not text:
        return ""
    return (
        str(text)
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
        .replace("'", '&#39;')
    )


def clean_markdown(text: str) -> str:
    """Remove markdown formatting for plain text display"""
    # Remove bold/italic
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'__(.+?)__', r'\1', text)
    text = re.sub(r'_(.+?)_', r'\1', text)
    
    # Remove inline code
    text = re.sub(r'`(.+?)`', r'\1', text)
    
    # Remove links but keep text
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)
    
    return text


def extract_references_from_content(content: str) -> list[str]:
    """Extract URLs from article content as references"""
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    urls = re.findall(url_pattern, content)
    # Remove duplicates while preserving order
    seen = set()
    unique_urls = []
    for url in urls:
        # Clean URL (remove trailing punctuation)
        url = url.rstrip('.,;:!?)\'\"')
        if url not in seen:
            seen.add(url)
            unique_urls.append(url)
    return unique_urls
