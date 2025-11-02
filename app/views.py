from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from .models import Contact_form

import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        # Validate required fields
        if not name or not email or not subject or not message:
            messages.error(request, 'All fields are required.')
            return redirect('contact')

        try:
            # Save to DB
            Contact_form.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )

            # =============================
            #  BREVO API EMAIL CONFIGURATION
            # =============================
            configuration = sib_api_v3_sdk.Configuration()
            configuration.api_key['api-key'] = settings.BREVO_API_KEY
            api_instance = sib_api_v3_sdk.TransactionalEmailsApi(sib_api_v3_sdk.ApiClient(configuration))

            # === (1) Email to admin ===
            admin_email = sib_api_v3_sdk.SendSmtpEmail(
                to=[{"email": settings.ADMIN_EMAIL}],
                sender={"email": settings.ADMIN_EMAIL, "name": "Contact Form"},
                subject=f"New Contact Message: {subject}",
                html_content=f"""
                    <p><strong>From:</strong> {name}</p>
                    <p><strong>Email:</strong> {email}</p>
                    <p><strong>Message:</strong></p>
                    <p>{message}</p>
                """
            )
            api_instance.send_transac_email(admin_email)

            # === (2) Auto-reply to user ===
            confirmation_email = sib_api_v3_sdk.SendSmtpEmail(
                to=[{"email": email}],
                sender={"email": settings.ADMIN_EMAIL, "name": "Support Team"},
                subject="We received your message",
                html_content=f"""
                    <p>Hi {name},</p>
                    <p>Thanks for contacting us! We’ve received your message and will get back to you soon.</p>
                    <p>Best regards,<br>The Support Team</p>
                """
            )
            api_instance.send_transac_email(confirmation_email)

            messages.success(request, 'Your message has been sent successfully!')
            return redirect('thankyou')

        except ApiException as e:
            print(f"Brevo API error: {e}")
            messages.error(request, 'Email sending failed. Please try again later.')
            return redirect('contact')

    return render(request, 'contact.html')


def thankyou_view(request):
    return render(request, 'thankyou.html')
