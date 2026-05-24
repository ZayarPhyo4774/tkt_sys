from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from tickets.forms import CommentForm, TicketFilterForm, TicketForm, TicketUpdateForm
from tickets.models import Ticket
from tickets.permissions import can_edit_ticket, can_view_ticket, is_agent, can_change_status
from tickets.services import (
    create_attachment,
    log_activity,
    notify_ticket_assigned,
    notify_ticket_created,
    notify_ticket_replied,
    notify_ticket_resolved,
)


def visible_tickets_for(user):
    if is_agent(user):
        return Ticket.objects.select_related("category", "created_by", "assigned_to")
    return Ticket.objects.filter(created_by=user).select_related("category", "created_by", "assigned_to")


@login_required
def ticket_list(request):
    tickets = visible_tickets_for(request.user)
    form = TicketFilterForm(request.GET or None)
    if form.is_valid():
        q = form.cleaned_data.get("q")
        if q:
            tickets = tickets.filter(Q(ticket_number__icontains=q) | Q(title__icontains=q) | Q(description__icontains=q))
        if form.cleaned_data.get("status"):
            tickets = tickets.filter(status=form.cleaned_data["status"])
        if form.cleaned_data.get("priority"):
            tickets = tickets.filter(priority=form.cleaned_data["priority"])
        if form.cleaned_data.get("category"):
            tickets = tickets.filter(category=form.cleaned_data["category"])

    paginator = Paginator(tickets, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "tickets/ticket_list.html", {"form": form, "page_obj": page_obj})


@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket.objects.select_related("category", "created_by", "assigned_to"), pk=pk)
    if not can_view_ticket(request.user, ticket):
        return HttpResponseForbidden("You do not have permission to view this ticket.")

    if request.method == "POST":
        comment_form = CommentForm(request.POST, request.FILES, allow_internal=is_agent(request.user))
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.ticket = ticket
            comment.author = request.user
            if not is_agent(request.user):
                comment.is_internal = False
            comment.save()
            create_attachment(ticket, request.user, comment_form.cleaned_data.get("attachment"), comment=comment)
            log_activity(ticket, request.user, "Reply added", "Internal note" if comment.is_internal else "Public reply")
            if not comment.is_internal:
                notify_ticket_replied(ticket, comment)
            messages.success(request, "Reply added.")
            return redirect("tickets:detail", pk=ticket.pk)
    else:
        comment_form = CommentForm(allow_internal=is_agent(request.user))

    comments = ticket.comments.select_related("author")
    if not is_agent(request.user):
        comments = comments.filter(is_internal=False)

    return render(
        request,
        "tickets/ticket_detail.html",
        {
            "ticket": ticket,
            "comments": comments,
            "comment_form": comment_form,
            "can_edit": can_edit_ticket(request.user, ticket),
        },
    )


@login_required
def ticket_create(request):
    if request.method == "POST":
        form = TicketForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.created_by = request.user
            ticket.save()
            create_attachment(ticket, request.user, form.cleaned_data.get("attachment"))
            log_activity(ticket, request.user, "Ticket created")
            notify_ticket_created(ticket)
            if ticket.assigned_to:
                notify_ticket_assigned(ticket)
            messages.success(request, f"Ticket {ticket.ticket_number} created.")
            return redirect("tickets:detail", pk=ticket.pk)
    else:
        form = TicketForm(user=request.user)
    return render(request, "tickets/ticket_form.html", {"form": form, "title": "Create ticket"})


@login_required
def ticket_edit(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not can_edit_ticket(request.user, ticket):
        return HttpResponseForbidden("You do not have permission to edit this ticket.")

    old_status = ticket.status
    old_assignee = ticket.assigned_to_id
    if request.method == "POST":
        form = TicketUpdateForm(request.POST, request.FILES, instance=ticket, user=request.user)
        if form.is_valid():
            ticket = form.save()
            create_attachment(ticket, request.user, form.cleaned_data.get("attachment"))
            log_activity(ticket, request.user, "Ticket updated")
            if old_assignee != ticket.assigned_to_id and ticket.assigned_to:
                log_activity(ticket, request.user, "Ticket assigned", f"Assigned to {ticket.assigned_to.get_full_name() or ticket.assigned_to.username}")
                notify_ticket_assigned(ticket)
            if old_status != ticket.status and ticket.status == Ticket.Status.RESOLVED:
                notify_ticket_resolved(ticket)
            messages.success(request, "Ticket updated.")
            return redirect("tickets:detail", pk=ticket.pk)
    else:
        form = TicketUpdateForm(instance=ticket, user=request.user)
    return render(request, "tickets/ticket_form.html", {"form": form, "title": f"Edit {ticket.ticket_number}", "ticket": ticket})


@login_required
def ticket_delete(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not is_agent(request.user) and ticket.created_by_id != request.user.id:
        return HttpResponseForbidden("You do not have permission to delete this ticket.")
    if request.method == "POST":
        ticket_number = ticket.ticket_number
        ticket.delete()
        messages.success(request, f"Ticket {ticket_number} deleted.")
        return redirect("tickets:list")
    return render(request, "tickets/ticket_confirm_delete.html", {"ticket": ticket})

# update status
@login_required
def ticket_status_update(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    if not can_change_status(request.user, ticket):
        return HttpResponseForbidden("Not allowed")

    if request.method == "POST":
        new_status = request.POST.get("status")

        if new_status in dict(Ticket.Status.choices):
            old_status = ticket.status
            ticket.status = new_status
            ticket.save(update_fields=["status"])

            log_activity(
                ticket,
                request.user,
                "Status updated",
                f"{old_status} → {new_status}"
            )

            if new_status == Ticket.Status.RESOLVED:
                notify_ticket_resolved(ticket)

            messages.success(request, "Status updated.")

    return redirect(request.META.get("HTTP_REFERER", "tickets:list"))