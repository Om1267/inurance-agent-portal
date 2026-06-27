"""
Email service using Flask-Mail with HTML templates.
"""
from typing import Optional, List
from flask import current_app
from flask_mail import Mail, Message
from utils.logger import get_logger

logger = get_logger("insurance.services.email")

mail = Mail()


def send_email(to: str | List[str], subject: str, html_body: str,
               cc: List[str] = None) -> bool:
    """Send an HTML email. Returns True on success."""
    try:
        recipients = [to] if isinstance(to, str) else to
        msg = Message(
            subject=subject,
            recipients=recipients,
            html=html_body,
            cc=cc or [],
        )
        mail.send(msg)
        logger.info(f"Email sent to {recipients} — Subject: {subject}")
        return True
    except Exception as e:
        logger.error(f"Email send failed to {to}: {e}")
        return False


# ── Email Templates ───────────────────────────────────────────────────────────

def _base_template(content: str, title: str = "Insurance Portal") -> str:
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>{title}</title>
    </head>
    <body style="margin:0;padding:0;font-family:'Segoe UI',Arial,sans-serif;background:#f4f6f8;">
      <table width="100%" cellpadding="0" cellspacing="0" style="background:#f4f6f8;padding:40px 0;">
        <tr><td align="center">
          <table width="600" cellpadding="0" cellspacing="0"
                 style="background:#ffffff;border-radius:12px;overflow:hidden;
                        box-shadow:0 4px 24px rgba(0,0,0,0.08);">
            <!-- Header -->
            <tr>
              <td style="background:linear-gradient(135deg,#1e3a8a,#3b82f6);
                         padding:32px 40px;text-align:center;">
                <h1 style="color:#ffffff;margin:0;font-size:24px;font-weight:700;
                           letter-spacing:0.5px;">
                  🏢 Enterprise Insurance
                </h1>
                <p style="color:#bfdbfe;margin:8px 0 0;font-size:13px;">
                  Management System
                </p>
              </td>
            </tr>
            <!-- Body -->
            <tr>
              <td style="padding:40px;">
                {content}
              </td>
            </tr>
            <!-- Footer -->
            <tr>
              <td style="background:#f8fafc;padding:20px 40px;text-align:center;
                         border-top:1px solid #e2e8f0;">
                <p style="color:#94a3b8;margin:0;font-size:12px;">
                  © 2024 Enterprise Insurance Management System.<br>
                  This is an automated email. Please do not reply directly.
                </p>
              </td>
            </tr>
          </table>
        </td></tr>
      </table>
    </body>
    </html>
    """


def send_policy_issued_email(to: str, proposer_name: str, policy_no: str,
                              company: str, start_date: str, end_date: str,
                              sum_insured: int, premium: int) -> bool:
    content = f"""
    <h2 style="color:#1e3a8a;margin-top:0;">Policy Issued Successfully ✅</h2>
    <p style="color:#475569;">Dear <strong>{proposer_name}</strong>,</p>
    <p style="color:#475569;">Your insurance policy has been <strong>successfully issued</strong>.
       Please find the details below.</p>
    <table width="100%" cellpadding="12" cellspacing="0"
           style="background:#f8fafc;border-radius:8px;border:1px solid #e2e8f0;margin:20px 0;">
      <tr><td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#64748b;">Policy Number</strong></td>
          <td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#1e3a8a;">{policy_no}</strong></td></tr>
      <tr><td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#64748b;">Insurance Company</strong></td>
          <td style="border-bottom:1px solid #e2e8f0;">{company}</td></tr>
      <tr><td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#64748b;">Policy Period</strong></td>
          <td style="border-bottom:1px solid #e2e8f0;">{start_date} to {end_date}</td></tr>
      <tr><td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#64748b;">Sum Insured</strong></td>
          <td style="border-bottom:1px solid #e2e8f0;color:#16a34a;font-weight:700;">
              ₹ {sum_insured:,}</td></tr>
      <tr><td><strong style="color:#64748b;">Total Premium</strong></td>
          <td><strong>₹ {premium:,}</strong></td></tr>
    </table>
    <p style="color:#475569;">
      Keep this email for your records. Your policy documents will be sent separately.
    </p>
    <p style="color:#475569;">Warm regards,<br><strong>Enterprise Insurance Team</strong></p>
    """
    return send_email(to, f"Policy Issued Successfully – {policy_no}",
                      _base_template(content, "Policy Issued"))


def send_renewal_email(to: str, proposer_name: str, policy_no: str,
                       company: str, start_date: str, end_date: str,
                       sum_insured: int, premium: int) -> bool:
    content = f"""
    <h2 style="color:#1e3a8a;margin-top:0;">Policy Renewed Successfully 🔄</h2>
    <p style="color:#475569;">Dear <strong>{proposer_name}</strong>,</p>
    <p style="color:#475569;">Your insurance policy <strong>{policy_no}</strong>
       has been <strong>successfully renewed</strong>.</p>
    <table width="100%" cellpadding="12" cellspacing="0"
           style="background:#f8fafc;border-radius:8px;border:1px solid #e2e8f0;margin:20px 0;">
      <tr><td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#64748b;">Company</strong></td>
          <td style="border-bottom:1px solid #e2e8f0;">{company}</td></tr>
      <tr><td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#64748b;">New Period</strong></td>
          <td style="border-bottom:1px solid #e2e8f0;">{start_date} to {end_date}</td></tr>
      <tr><td style="border-bottom:1px solid #e2e8f0;"><strong style="color:#64748b;">Sum Insured</strong></td>
          <td style="border-bottom:1px solid #e2e8f0;color:#16a34a;">₹ {sum_insured:,}</td></tr>
      <tr><td><strong style="color:#64748b;">Premium</strong></td>
          <td><strong>₹ {premium:,}</strong></td></tr>
    </table>
    <p style="color:#475569;">Warm regards,<br><strong>Enterprise Insurance Team</strong></p>
    """
    return send_email(to, f"Policy Renewal Confirmation – {policy_no}",
                      _base_template(content, "Policy Renewed"))


def send_renewal_reminder_email(to: str, proposer_name: str, policy_no: str,
                                 company: str, expiry_date: str,
                                 sum_insured: int, premium: int) -> bool:
    content = f"""
    <h2 style="color:#dc2626;margin-top:0;">⚠️ Policy Expiring Soon</h2>
    <p style="color:#475569;">Dear <strong>{proposer_name}</strong>,</p>
    <p style="color:#475569;">Your insurance policy <strong>{policy_no}</strong> with
       <strong>{company}</strong> is expiring on
       <strong style="color:#dc2626;">{expiry_date}</strong>.</p>
    <p style="color:#475569;">Please renew your policy before the expiry date to
       continue enjoying uninterrupted coverage.</p>
    <table width="100%" cellpadding="12" cellspacing="0"
           style="background:#fef2f2;border-radius:8px;border:1px solid #fecaca;margin:20px 0;">
      <tr><td><strong style="color:#64748b;">Sum Insured</strong></td>
          <td>₹ {sum_insured:,}</td></tr>
      <tr><td><strong style="color:#64748b;">Premium</strong></td>
          <td>₹ {premium:,}</td></tr>
    </table>
    <p style="color:#475569;">Contact your agent for renewal assistance.</p>
    <p style="color:#475569;">Warm regards,<br><strong>Enterprise Insurance Team</strong></p>
    """
    return send_email(to, f"Policy Renewal Reminder – {policy_no}",
                      _base_template(content, "Renewal Reminder"))


def send_otp_email(to: str, otp: str, name: str = "User") -> bool:
    content = f"""
    <h2 style="color:#1e3a8a;margin-top:0;">Password Reset OTP 🔐</h2>
    <p style="color:#475569;">Dear <strong>{name}</strong>,</p>
    <p style="color:#475569;">Use the following OTP to reset your password.
       This OTP is valid for <strong>10 minutes</strong>.</p>
    <div style="text-align:center;margin:32px 0;">
      <span style="font-size:40px;font-weight:900;letter-spacing:12px;
                   color:#1e3a8a;background:#eff6ff;padding:16px 32px;
                   border-radius:12px;border:2px dashed #3b82f6;">
        {otp}
      </span>
    </div>
    <p style="color:#94a3b8;font-size:13px;">
      If you did not request a password reset, please ignore this email
      or contact support immediately.
    </p>
    """
    return send_email(to, "Password Reset OTP – Enterprise Insurance",
                      _base_template(content, "OTP Verification"))


def send_welcome_email(to: str, name: str, role: str, temp_password: str = None) -> bool:
    password_section = f"""
    <p style="color:#475569;">Your temporary password: <strong style="color:#1e3a8a;">{temp_password}</strong></p>
    <p style="color:#dc2626;font-size:13px;">Please change your password after first login.</p>
    """ if temp_password else ""

    content = f"""
    <h2 style="color:#1e3a8a;margin-top:0;">Welcome to Enterprise Insurance! 🎉</h2>
    <p style="color:#475569;">Dear <strong>{name}</strong>,</p>
    <p style="color:#475569;">Your account has been created successfully with the role:
       <strong style="color:#3b82f6;">{role.title()}</strong>.</p>
    {password_section}
    <p style="color:#475569;">Warm regards,<br><strong>Enterprise Insurance Team</strong></p>
    """
    return send_email(to, "Welcome to Enterprise Insurance Management System",
                      _base_template(content, "Welcome"))


def send_claim_status_email(to: str, name: str, claim_id: str, policy_no: str,
                             status: str, note: str = "") -> bool:
    status_colors = {
        "approved": "#16a34a",
        "rejected": "#dc2626",
        "under_review": "#d97706",
        "paid": "#2563eb",
    }
    color = status_colors.get(status, "#475569")
    content = f"""
    <h2 style="color:#1e3a8a;margin-top:0;">Claim Status Update</h2>
    <p style="color:#475569;">Dear <strong>{name}</strong>,</p>
    <p style="color:#475569;">Your claim <strong>{claim_id}</strong> for policy
       <strong>{policy_no}</strong> has been updated.</p>
    <div style="text-align:center;margin:24px 0;">
      <span style="font-size:20px;font-weight:700;color:{color};background:#f8fafc;
                   padding:12px 24px;border-radius:8px;border:2px solid {color};">
        {status.replace('_', ' ').upper()}
      </span>
    </div>
    {f'<p style="color:#475569;"><strong>Note:</strong> {note}</p>' if note else ''}
    <p style="color:#475569;">Warm regards,<br><strong>Enterprise Insurance Team</strong></p>
    """
    return send_email(to, f"Claim Status Update – {claim_id}",
                      _base_template(content, "Claim Update"))
