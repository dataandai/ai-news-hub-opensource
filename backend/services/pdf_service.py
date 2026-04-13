"""
PDF Generation Service

Generates PDF versions of newsletter content for Premium subscribers.
Uses WeasyPrint for HTML-to-PDF conversion.
"""
import os
import logging
from datetime import datetime
from typing import Dict, Optional, Any
import tempfile

logger = logging.getLogger(__name__)

# Check if WeasyPrint is available
try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    logger.warning("WeasyPrint not installed. PDF generation will be disabled.")


# PDF Storage directory
PDF_STORAGE_DIR = os.environ.get("PDF_STORAGE_DIR", "/app/data/pdfs")


class PDFGenerationService:
    """
    Service for generating PDF versions of newsletter content.
    
    Features:
    - HTML to PDF conversion
    - Custom styling for print
    - Knowledge graph visualization export
    - Storage management
    """
    
    def __init__(self):
        os.makedirs(PDF_STORAGE_DIR, exist_ok=True)
    
    def _get_pdf_css(self) -> str:
        """Return CSS optimized for PDF generation"""
        return """
        @page {
            size: A4;
            margin: 1.5cm;
            @top-center {
                content: "AI News Portal";
                font-size: 8px;
                color: #999;
            }
            @bottom-center {
                content: "Page " counter(page);
                font-size: 8px;
                color: #999;
            }
        }
        
        body {
            font-family: 'Georgia', 'Times New Roman', serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #1a1a2e;
        }
        
        h1 {
            font-size: 24pt;
            color: #1a1a2e;
            margin-bottom: 10px;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        
        h2 {
            font-size: 16pt;
            color: #333;
            margin-top: 20px;
            margin-bottom: 10px;
        }
        
        h3 {
            font-size: 13pt;
            color: #444;
            margin-top: 15px;
            margin-bottom: 8px;
        }
        
        p {
            margin-bottom: 12px;
            text-align: justify;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px 15px;
            margin: -1.5cm -1.5cm 15px -1.5cm;
            text-align: center;
        }
        
        .header h1 {
            color: white;
            border: none;
            margin: 0;
        }
        
        .category-section {
            page-break-inside: avoid;
            margin-bottom: 30px;
            padding: 15px;
            background: #f8f9fa;
            border-left: 4px solid #667eea;
        }
        
        .article-card {
            background: white;
            padding: 15px;
            margin-bottom: 15px;
            border: 1px solid #ddd;
            page-break-inside: avoid;
        }
        
        .article-title {
            font-weight: bold;
            color: #1a1a2e;
            margin-bottom: 5px;
        }
        
        .article-summary {
            color: #555;
            font-size: 10pt;
        }
        
        .knowledge-graph-placeholder {
            background: #f0f0f0;
            padding: 20px;
            text-align: center;
            border: 1px dashed #ccc;
            margin: 20px 0;
        }
        
        .sources-section {
            font-size: 9pt;
            color: #666;
            margin-top: 30px;
            padding-top: 15px;
            border-top: 1px solid #ddd;
        }
        
        .footer {
            margin-top: 20px;
            padding-top: 10px;
            border-top: 1px solid #667eea;
            text-align: center;
            font-size: 8pt;
            color: #999;
        }
        
        a {
            color: #667eea;
            text-decoration: none;
        }
        
        ul, ol {
            margin-left: 20px;
            margin-bottom: 15px;
        }
        
        li {
            margin-bottom: 5px;
        }
        
        .tldr {
            background: #e8f0fe;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        
        .tldr h4 {
            margin: 0 0 10px 0;
            color: #1a73e8;
        }
        """
    
    def _build_newsletter_html(self, content: Dict[str, Any]) -> str:
        """Build HTML content for the newsletter PDF"""
        
        category_summaries = content.get("category_summaries", {})
        agent_article = {
            "title": content.get("agent_article_title"),
            "content": content.get("agent_article_content"),
            "summary": content.get("agent_article_summary"),
        }
        
        html_parts = [
            f"""<!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>AI News Portal - Premium Newsletter</title>
            </head>
            <body>
                <div class="header">
                    <h1>🤖 AI News Portal</h1>
                    <p>Premium Newsletter - {datetime.now().strftime("%B %d, %Y")}</p>
                </div>
            """
        ]
        
        # Category summaries
        if category_summaries:
            html_parts.append("<h2>📊 Your Weekly Category Summaries</h2>")
            
            for category, data in category_summaries.items():
                summary = data.get("summary", "")
                articles = data.get("articles", [])
                
                html_parts.append(f"""
                <div class="category-section">
                    <h3>{category}</h3>
                    <p>{summary}</p>
                """)
                
                if articles:
                    html_parts.append("<p><strong>Featured Articles:</strong></p><ul>")
                    for article in articles[:3]:
                        title = article.get("title", "Untitled")
                        html_parts.append(f"<li>{title}</li>")
                    html_parts.append("</ul>")
                
                html_parts.append("</div>")
        
        # Agent-generated article
        if agent_article.get("title") and agent_article.get("content"):
            html_parts.append(f"""
            <h2>🔬 Your Custom Research Report</h2>
            <div class="article-card">
                <h3 class="article-title">{agent_article['title']}</h3>
            """)
            
            if agent_article.get("summary"):
                html_parts.append(f"""
                <div class="tldr">
                    <h4>TL;DR</h4>
                    <p>{agent_article['summary']}</p>
                </div>
                """)
            
            html_parts.append(f"""
                <div class="article-content">
                    {agent_article['content']}
                </div>
            </div>
            """)
        
        # Footer
        html_parts.append(f"""
            <div class="footer">
                <p>Generated by AI News Portal</p>
                <p>© {datetime.now().year} AI News Portal. Premium subscriber content.</p>
                <p><a href="https://theainewshub.com">theainewshub.com</a></p>
            </div>
            </body>
            </html>
        """)
        
        return "".join(html_parts)
    
    def generate_pdf(self, content: Dict[str, Any], subscriber_id: int) -> Optional[str]:
        """
        Generate a PDF from newsletter content.
        
        Args:
            content: Dictionary containing newsletter content (category_summaries, agent_article, etc.)
            subscriber_id: ID of the subscriber
            
        Returns:
            Path to the generated PDF file, or None if generation failed
        """
        if not WEASYPRINT_AVAILABLE:
            logger.error("WeasyPrint not available. Cannot generate PDF.")
            return None
        
        try:
            # Build HTML
            html_content = self._build_newsletter_html(content)
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"newsletter_{subscriber_id}_{timestamp}.pdf"
            filepath = os.path.join(PDF_STORAGE_DIR, filename)
            
            # Generate PDF
            html = HTML(string=html_content)
            css = CSS(string=self._get_pdf_css())
            html.write_pdf(filepath, stylesheets=[css])
            
            logger.info(f"✅ PDF generated: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ PDF generation failed: {e}")
            return None
    
    def generate_article_pdf(self, article: Dict[str, Any]) -> Optional[str]:
        """
        Generate a PDF for a single article.
        
        Args:
            article: Article data with title, content, etc.
            
        Returns:
            Path to the generated PDF file
        """
        if not WEASYPRINT_AVAILABLE:
            return None
        
        try:
            html_content = f"""<!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>{article.get('title', 'AI News Article')}</title>
            </head>
            <body>
                <div class="header">
                    <h1>🤖 AI News Portal</h1>
                </div>
                
                <h1>{article.get('title', 'Article')}</h1>
                
                <p style="color: #666; font-size: 10pt;">
                    {article.get('category', '')} | 
                    {article.get('timestamp', datetime.now().strftime('%Y-%m-%d'))}
                </p>
                
                <div class="article-content">
                    {article.get('summary', '')}
                </div>
                
                <div class="footer">
                    <p>Generated by AI News Portal</p>
                </div>
            </body>
            </html>
            """
            
            article_id = article.get('id', 'unknown')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"article_{article_id}_{timestamp}.pdf"
            filepath = os.path.join(PDF_STORAGE_DIR, filename)
            
            html = HTML(string=html_content)
            css = CSS(string=self._get_pdf_css())
            html.write_pdf(filepath, stylesheets=[css])
            
            logger.info(f"✅ Article PDF generated: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ Article PDF generation failed: {e}")
            return None
    
    def cleanup_old_pdfs(self, days: int = 30):
        """Remove PDFs older than specified days"""
        import time
        
        cutoff = time.time() - (days * 86400)
        count = 0
        
        for filename in os.listdir(PDF_STORAGE_DIR):
            filepath = os.path.join(PDF_STORAGE_DIR, filename)
            if os.path.isfile(filepath) and os.path.getmtime(filepath) < cutoff:
                os.remove(filepath)
                count += 1
        
        if count > 0:
            logger.info(f"🗑️ Cleaned up {count} old PDF files")


# Singleton instance
_pdf_service = None

def get_pdf_service() -> PDFGenerationService:
    global _pdf_service
    if _pdf_service is None:
        _pdf_service = PDFGenerationService()
    return _pdf_service
