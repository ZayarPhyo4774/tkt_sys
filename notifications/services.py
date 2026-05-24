from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse


def send_ticket_email(ticket, subject, message, recipients):
    recipients = [email for email in recipients if email]
    if not recipients:
        return 0

    body = (
        f"{message}\n\n"
        f"Ticket: {ticket.ticket_number} - {ticket.title}\n"
        f"Status: {ticket.get_status_display()}\n"
        f"Priority: {ticket.get_priority_display()}\n"
        f"View path: {reverse('tickets:detail', kwargs={'pk': ticket.pk})}\n"
    )
    return send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, recipients, fail_silently=True)
