from notifications.services import send_ticket_email
from tickets.models import TicketActivityLog, TicketAttachment


def log_activity(ticket, actor, action, details=""):
    return TicketActivityLog.objects.create(ticket=ticket, actor=actor if actor.is_authenticated else None, action=action, details=details)


def create_attachment(ticket, uploaded_by, uploaded_file, comment=None):
    if not uploaded_file:
        return None
    return TicketAttachment.objects.create(
        ticket=ticket,
        comment=comment,
        uploaded_by=uploaded_by,
        file=uploaded_file,
        original_name=uploaded_file.name,
    )


def notify_ticket_created(ticket):
    send_ticket_email(ticket, "Ticket created", "Your support ticket has been created.", [ticket.created_by.email])


def notify_ticket_assigned(ticket):
    if ticket.assigned_to:
        send_ticket_email(ticket, "Ticket assigned", "A ticket has been assigned to you.", [ticket.assigned_to.email])


def notify_ticket_replied(ticket, comment):
    recipients = [ticket.created_by.email]
    if ticket.assigned_to and ticket.assigned_to_id != comment.author_id:
        recipients.append(ticket.assigned_to.email)
    send_ticket_email(ticket, "New ticket reply", "A new reply was added to the ticket.", recipients)


def notify_ticket_resolved(ticket):
    send_ticket_email(ticket, "Ticket resolved", "Your ticket has been marked as resolved.", [ticket.created_by.email])
