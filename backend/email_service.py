"""
Email Service for AI News Hub
Uses Brevo (SendinBlue) HTTP API for sending emails
"""
import os
import requests
import secrets
from datetime import datetime
from typing import Optional

# Brevo API Configuration
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "info@theainewshub.com")
SENDER_NAME = os.getenv("SENDER_NAME", "The AI News Hub")
BASE_URL = os.getenv("BASE_URL", "https://theainewshub.com")

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def generate_verification_token() -> str:
    """Generate a secure verification token"""
    return secrets.token_urlsafe(32)


def send_email(to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
    """
    Send an email using Brevo HTTP API
    Returns True if successful, False otherwise
    """
    if not BREVO_API_KEY:
        print("❌ BREVO_API_KEY not configured - email not sent")
        return False
    
    try:
        headers = {
            "accept": "application/json",
            "api-key": BREVO_API_KEY,
            "content-type": "application/json"
        }
        
        payload = {
            "sender": {"name": SENDER_NAME, "email": SENDER_EMAIL},
            "to": [{"email": to_email}],
            "subject": subject,
            "htmlContent": html_content
        }
        
        if text_content:
            payload["textContent"] = text_content
        
        response = requests.post(BREVO_API_URL, json=payload, headers=headers, timeout=30)
        
        if response.status_code in [200, 201]:
            print(f"✅ Email sent to {to_email}")
            return True
        else:
            print(f"❌ Brevo API error: {response.status_code} - {response.text}")
            return False
        
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")
        return False


def send_verification_email(to_email: str, token: str) -> bool:
    """Send verification email to new subscriber"""
    verify_url = f"{BASE_URL}/api/newsletter/verify?token={token}"
    
    subject = "Verify your subscription to The AI News Hub"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background: #1e293b; border-radius: 16px; padding: 40px; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .logo {{ font-size: 24px; font-weight: bold; color: #a855f7; }}
            h1 {{ color: #fff; font-size: 28px; margin-bottom: 20px; }}
            p {{ color: #94a3b8; line-height: 1.6; }}
            .button {{ display: inline-block; background: linear-gradient(135deg, #a855f7, #6366f1); color: white; padding: 14px 32px; text-decoration: none; border-radius: 8px; font-weight: bold; margin: 20px 0; }}
            .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #334155; font-size: 12px; color: #64748b; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="logo">🤖 The AI News Hub</div>
            </div>
            <h1>Confirm Your Subscription</h1>
            <p>Thank you for subscribing to The AI News Hub newsletter! You're one click away from receiving AI insights directly to your inbox.</p>
            <p>Click the button below to verify your email address:</p>
            <p style="text-align: center;">
                <a href="{verify_url}" class="button">Verify Email</a>
            </p>
            <p>Or copy and paste this link:</p>
            <p style="word-break: break-all; color: #a855f7;">{verify_url}</p>
            <p>This link expires in 24 hours.</p>
            <div class="footer">
                <p>If you didn't subscribe to our newsletter, you can safely ignore this email.</p>
                <p>© 2024 The AI News Hub. Your daily source for AI intelligence.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_content = f"""
    Confirm Your Subscription to The AI News Hub
    
    Thank you for subscribing! Click the link below to verify your email:
    
    {verify_url}
    
    This link expires in 24 hours.
    
    If you didn't subscribe, you can safely ignore this email.
    """
    
    return send_email(to_email, subject, html_content, text_content)


def send_welcome_email(to_email: str) -> bool:
    """Send welcome email after successful verification"""
    subject = "Welcome to The AI News Hub! 🚀"
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body { font-family: 'Segoe UI', Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 20px; }
            .container { max-width: 600px; margin: 0 auto; background: #1e293b; border-radius: 16px; padding: 40px; }
            .header { text-align: center; margin-bottom: 30px; }
            .logo { font-size: 24px; font-weight: bold; color: #a855f7; }
            h1 { color: #fff; font-size: 28px; margin-bottom: 20px; }
            p { color: #94a3b8; line-height: 1.6; }
            .feature { background: #0f172a; padding: 15px; border-radius: 8px; margin: 10px 0; }
            .button { display: inline-block; background: linear-gradient(135deg, #a855f7, #6366f1); color: white; padding: 14px 32px; text-decoration: none; border-radius: 8px; font-weight: bold; margin: 20px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="logo">🤖 The AI News Hub</div>
            </div>
            <h1>You're In! Welcome Aboard 🎉</h1>
            <p>Your email has been verified and you're now subscribed to The AI News Hub newsletter.</p>
            
            <h3 style="color: #fff;">What to expect:</h3>
            <div class="feature">📰 Daily AI news curated by specialized AI agents</div>
            <div class="feature">🔬 Deep dives into cutting-edge research</div>
            <div class="feature">💡 Insights from medical AI to quantum computing</div>
            
            <p style="text-align: center;">
                <a href="https://theainewshub.com" class="button">Explore Latest Articles</a>
            </p>
            
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #334155; font-size: 12px; color: #64748b;">
                <p>You can unsubscribe anytime from your account settings.</p>
                <p>© 2024 The AI News Hub</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_content)


def send_newsletter(to_emails: list, subject: str, html_content: str) -> dict:
    """
    Send newsletter to multiple subscribers
    Returns dict with success/fail counts
    """
    results = {"sent": 0, "failed": 0, "errors": []}
    
    for email in to_emails:
        if send_email(email, subject, html_content):
            results["sent"] += 1
        else:
            results["failed"] += 1
            results["errors"].append(email)
    
    return results



def generate_verification_token() -> str:
    """Generate a secure verification token"""
    return secrets.token_urlsafe(32)


def send_email(to_email: str, subject: str, html_content: str, text_content: str = None) -> bool:
    """
    Send an email using GoDaddy SMTP
    Returns True if successful, False otherwise
    """
    if not SMTP_PASSWORD:
        print("❌ SMTP_PASSWORD not configured - email not sent")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{SMTP_FROM_NAME} <{SMTP_USER}>"
        msg["To"] = to_email
        
        # Add text and HTML parts
        if text_content:
            msg.attach(MIMEText(text_content, "plain"))
        msg.attach(MIMEText(html_content, "html"))
        
        # Connect and send via SSL
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, to_email, msg.as_string())
        
        print(f"✅ Email sent to {to_email}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")
        return False


def send_verification_email(to_email: str, token: str) -> bool:
    """Send verification email to new subscriber"""
    verify_url = f"{BASE_URL}/api/newsletter/verify?token={token}"
    
    subject = "Verify your subscription to The AI News Hub"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background: #1e293b; border-radius: 16px; padding: 40px; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .logo {{ font-size: 24px; font-weight: bold; color: #a855f7; }}
            h1 {{ color: #fff; font-size: 28px; margin-bottom: 20px; }}
            p {{ color: #94a3b8; line-height: 1.6; }}
            .button {{ display: inline-block; background: linear-gradient(135deg, #a855f7, #6366f1); color: white; padding: 14px 32px; text-decoration: none; border-radius: 8px; font-weight: bold; margin: 20px 0; }}
            .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #334155; font-size: 12px; color: #64748b; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="logo">🤖 The AI News Hub</div>
            </div>
            <h1>Confirm Your Subscription</h1>
            <p>Thank you for subscribing to The AI News Hub newsletter! You're one click away from receiving daily AI insights directly to your inbox.</p>
            <p>Click the button below to verify your email address:</p>
            <p style="text-align: center;">
                <a href="{verify_url}" class="button">Verify Email</a>
            </p>
            <p>Or copy and paste this link:</p>
            <p style="word-break: break-all; color: #a855f7;">{verify_url}</p>
            <p>This link expires in 24 hours.</p>
            <div class="footer">
                <p>If you didn't subscribe to our newsletter, you can safely ignore this email.</p>
                <p>© 2024 The AI News Hub. Your daily source for AI intelligence.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_content = f"""
    Confirm Your Subscription to The AI News Hub
    
    Thank you for subscribing! Click the link below to verify your email:
    
    {verify_url}
    
    This link expires in 24 hours.
    
    If you didn't subscribe, you can safely ignore this email.
    """
    
    return send_email(to_email, subject, html_content, text_content)


def send_welcome_email(to_email: str) -> bool:
    """Send welcome email after successful verification"""
    subject = "Welcome to The AI News Hub! 🚀"
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body { font-family: 'Segoe UI', Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 20px; }
            .container { max-width: 600px; margin: 0 auto; background: #1e293b; border-radius: 16px; padding: 40px; }
            .header { text-align: center; margin-bottom: 30px; }
            .logo { font-size: 24px; font-weight: bold; color: #a855f7; }
            h1 { color: #fff; font-size: 28px; margin-bottom: 20px; }
            p { color: #94a3b8; line-height: 1.6; }
            .feature { background: #0f172a; padding: 15px; border-radius: 8px; margin: 10px 0; }
            .feature-icon { font-size: 20px; margin-right: 10px; }
            .button { display: inline-block; background: linear-gradient(135deg, #a855f7, #6366f1); color: white; padding: 14px 32px; text-decoration: none; border-radius: 8px; font-weight: bold; margin: 20px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="logo">🤖 The AI News Hub</div>
            </div>
            <h1>You're In! Welcome Aboard 🎉</h1>
            <p>Your email has been verified and you're now subscribed to The AI News Hub newsletter.</p>
            
            <h3 style="color: #fff;">What to expect:</h3>
            <div class="feature">
                <span class="feature-icon">📰</span> Daily AI news curated by specialized AI agents
            </div>
            <div class="feature">
                <span class="feature-icon">🔬</span> Deep dives into cutting-edge research
            </div>
            <div class="feature">
                <span class="feature-icon">💡</span> Insights from medical AI to quantum computing
            </div>
            
            <p style="text-align: center;">
                <a href="https://theainewshub.com" class="button">Explore Latest Articles</a>
            </p>
            
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #334155; font-size: 12px; color: #64748b;">
                <p>You can update your preferences or unsubscribe anytime from your account settings.</p>
                <p>© 2024 The AI News Hub</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_content)


def send_newsletter(to_emails: list, subject: str, html_content: str) -> dict:
    """
    Send newsletter to multiple subscribers
    Returns dict with success/fail counts
    """
    results = {"sent": 0, "failed": 0, "errors": []}
    
    for email in to_emails:
        if send_email(email, subject, html_content):
            results["sent"] += 1
        else:
            results["failed"] += 1
            results["errors"].append(email)
    
    return results
