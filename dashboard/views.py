from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render

from tickets.models import Ticket, TicketActivityLog
from tickets.permissions import is_admin, is_agent


@login_required
def home(request):
    if is_admin(request.user):
        tickets = Ticket.objects.all()
        dashboard_type = "Admin"
    elif is_agent(request.user):
        tickets = Ticket.objects.filter(assigned_to=request.user)
        dashboard_type = "Agent"
    else:
        tickets = Ticket.objects.filter(created_by=request.user)
        dashboard_type = "Customer"

    stats = {
        "total": tickets.count(),
        "open": tickets.filter(status=Ticket.Status.OPEN).count(),
        "pending": tickets.filter(status=Ticket.Status.PENDING).count(),
        "closed": tickets.filter(status=Ticket.Status.CLOSED).count(),
    }
    status_chart = list(tickets.values("status").annotate(total=Count("id")).order_by("status"))
    priority_chart = list(tickets.values("priority").annotate(total=Count("id")).order_by("priority"))
    recent_tickets = tickets.select_related("category", "assigned_to")[:6]
    recent_activity = TicketActivityLog.objects.select_related("ticket", "actor")
    if not is_agent(request.user):
        recent_activity = recent_activity.filter(ticket__created_by=request.user)
    recent_activity = recent_activity[:8]

    return render(
        request,
        "dashboard/home.html",
        {
            "dashboard_type": dashboard_type,
            "stats": stats,
            "status_chart": status_chart,
            "priority_chart": priority_chart,
            "recent_tickets": recent_tickets,
            "recent_activity": recent_activity,
        },
    )
