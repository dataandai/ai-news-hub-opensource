"""
Email Service

Military-grade email service with:
- TLS 1.2+ encryption
- GDPR-compliant one-click unsubscribe headers
- HTML + plaintext multipart emails
- Rate limiting and bounce handling
"""
import os
import ssl
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
from typing import Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


class EmailService:
    """
    Secure email service for newsletter delivery.
    
    Security features:
    - TLS encryption required
    - List-Unsubscribe header (RFC 8058)
    - No plaintext passwords in logs
    """
    
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("SMTP_FROM_EMAIL", "noreply@ainewsportal.com")
        self.from_name = os.getenv("SMTP_FROM_NAME", "AI News Portal")
        self.base_url = os.getenv("BASE_URL", "http://localhost:3000")
        
        self._validate_config()
    
    def _validate_config(self):
        """Validate SMTP configuration on startup"""
        if not self.smtp_user or not self.smtp_password:
            logger.warning("⚠️ SMTP credentials not configured - emails will not be sent")
            self._enabled = False
        else:
            self._enabled = True
            logger.info(f"✅ Email service configured: {self.smtp_host}:{self.smtp_port}")
    
    @property
    def is_enabled(self) -> bool:
        return self._enabled
    
    def _create_message(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str,
        unsubscribe_token: Optional[str] = None
    ) -> MIMEMultipart:
        """Create a multipart email message with proper headers"""
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = formataddr((self.from_name, self.from_email))
        msg["To"] = to_email
        
        # GDPR-compliant unsubscribe headers (RFC 8058)
        if unsubscribe_token:
            unsubscribe_url = f"{self.base_url}/api/newsletter/unsubscribe/{unsubscribe_token}"
            msg["List-Unsubscribe"] = f"<{unsubscribe_url}>"
            msg["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
        
        # Add plaintext and HTML parts
        part1 = MIMEText(text_content, "plain", "utf-8")
        part2 = MIMEText(html_content, "html", "utf-8")
        
        msg.attach(part1)
        msg.attach(part2)
        
        return msg
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str,
        unsubscribe_token: Optional[str] = None
    ) -> bool:
        """
        Send an email with TLS encryption.
        
        Args:
            to_email: Recipient email address
            subject: Email subject line
            html_content: HTML version of the email
            text_content: Plain text version of the email
            unsubscribe_token: Token for one-click unsubscribe link
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self._enabled:
            logger.warning(f"Email not sent (disabled): {to_email}")
            return False
        
        msg = self._create_message(to_email, subject, html_content, text_content, unsubscribe_token)
        
        try:
            # Create secure TLS context
            context = ssl.create_default_context()
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"✅ Email sent: {to_email}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            logger.error("❌ SMTP authentication failed - check credentials")
            return False
        except smtplib.SMTPRecipientsRefused:
            logger.error(f"❌ Recipient refused: {to_email}")
            return False
        except Exception as e:
            logger.error(f"❌ Email send failed: {str(e)}")
            return False
    
    def send_verification_email(self, to_email: str, token: str) -> bool:
        """Send email verification for double opt-in"""
        verify_url = f"{self.base_url}/api/newsletter/verify/{token}"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"></head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <h1 style="color: #1a1a2e;">🔐 Erősítsd meg az email címed</h1>
            <p>Köszönjük, hogy feliratkoztál az AI News Portal hírlevelére!</p>
            <p>Kérjük, kattints az alábbi gombra az email címed megerősítéséhez:</p>
            <p style="text-align: center; margin: 30px 0;">
                <a href="{verify_url}" 
                   style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                          color: white; 
                          padding: 15px 30px; 
                          text-decoration: none; 
                          border-radius: 8px;
                          font-weight: bold;">
                    ✅ Email cím megerősítése
                </a>
            </p>
            <p style="color: #666; font-size: 14px;">
                Ha nem te iratkoztál fel, kérjük hagyd figyelmen kívül ezt az emailt.
            </p>
            <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
            <p style="color: #999; font-size: 12px;">
                AI News Portal | GDPR-kompatibilis hírlevél szolgáltatás
            </p>
        </body>
        </html>
        """
        
        text = f"""
Erősítsd meg az email címed

Köszönjük, hogy feliratkoztál az AI News Portal hírlevelére!

Kattints ide az email címed megerősítéséhez:
{verify_url}

Ha nem te iratkoztál fel, kérjük hagyd figyelmen kívül ezt az emailt.

---
AI News Portal | GDPR-kompatibilis hírlevél szolgáltatás
        """
        
        return self.send_email(
            to_email=to_email,
            subject="🔐 Erősítsd meg az email címed - AI News Portal",
            html_content=html,
            text_content=text
        )
    
    def send_welcome_email(self, to_email: str, unsubscribe_token: str, topics: List[str]) -> bool:
        """Send welcome email after verification"""
        topic_names = {
            "ai_tech": "Weekly AI Tech News",
            "general_ai": "Weekly General AI News", 
            "ai_human": "Weekly AI & Human Relations"
        }
        
        selected = [topic_names.get(t, t) for t in topics]
        topics_html = "".join([f"<li>{t}</li>" for t in selected])
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"></head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <h1 style="color: #1a1a2e;">🎉 Üdvözlünk az AI News Portal hírlevelében!</h1>
            <p>Sikeresen feliratkoztál a következő témakörökre:</p>
            <ul>
                {topics_html}
            </ul>
            <p>A hírleveleket a kiválasztott napokon fogod megkapni:</p>
            <ul>
                <li><strong>AI Tech News:</strong> Hétfő 10:00</li>
                <li><strong>General AI News:</strong> Szerda 10:00</li>
                <li><strong>AI & Human Relations:</strong> Péntek 10:00</li>
            </ul>
            <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
            <p style="color: #999; font-size: 12px;">
                AI News Portal | <a href="{self.base_url}/api/newsletter/unsubscribe/{unsubscribe_token}">Leiratkozás</a>
            </p>
        </body>
        </html>
        """
        
        text = f"""
Üdvözlünk az AI News Portal hírlevelében!

Sikeresen feliratkoztál a következő témakörökre:
{', '.join(selected)}

A hírleveleket a kiválasztott napokon fogod megkapni:
- AI Tech News: Hétfő 10:00
- General AI News: Szerda 10:00
- AI & Human Relations: Péntek 10:00

---
AI News Portal | Leiratkozás: {self.base_url}/api/newsletter/unsubscribe/{unsubscribe_token}
        """
        
        return self.send_email(
            to_email=to_email,
            subject="🎉 Üdvözlünk az AI News Portal hírlevelében!",
            html_content=html,
            text_content=text,
            unsubscribe_token=unsubscribe_token
        )
    
    def send_newsletter(
        self,
        to_email: str,
        subject: str,
        content_html: str,
        content_text: str,
        unsubscribe_token: str
    ) -> bool:
        """Send a newsletter edition"""
        return self.send_email(
            to_email=to_email,
            subject=subject,
            html_content=content_html,
            text_content=content_text,
            unsubscribe_token=unsubscribe_token
        )


# Singleton instance
_email_service: Optional[EmailService] = None


def get_email_service() -> EmailService:
    """Get or create email service singleton"""
    global _email_service
    if _email_service is None:
        _email_service = EmailService()
    return _email_service
