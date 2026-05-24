from django.contrib import admin

from tickets.models import Ticket, TicketActivityLog, TicketAttachment, TicketCategory, TicketComment


class TicketAttachmentInline(admin.TabularInline):
    model = TicketAttachment
    extra = 0


class TicketCommentInline(admin.TabularInline):
    model = TicketComment
    extra = 0
    fields = ("author", "body", "is_internal", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("ticket_number", "title", "status", "priority", "category", "created_by", "assigned_to", "created_at")
    list_filter = ("status", "priority", "category", "created_at")
    search_fields = ("ticket_number", "title", "description", "created_by__username", "assigned_to__username")
    readonly_fields = ("ticket_number", "created_at", "updated_at", "resolved_at", "closed_at")
    inlines = [TicketCommentInline, TicketAttachmentInline]


@admin.register(TicketCategory)
class TicketCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    search_fields = ("name",)
    list_filter = ("is_active",)


@admin.register(TicketComment)
class TicketCommentAdmin(admin.ModelAdmin):
    list_display = ("ticket", "author", "is_internal", "created_at")
    list_filter = ("is_internal", "created_at")
    search_fields = ("ticket__ticket_number", "body", "author__username")


@admin.register(TicketAttachment)
class TicketAttachmentAdmin(admin.ModelAdmin):
    list_display = ("original_name", "ticket", "uploaded_by", "uploaded_at")
    search_fields = ("original_name", "ticket__ticket_number")


@admin.register(TicketActivityLog)
class TicketActivityLogAdmin(admin.ModelAdmin):
    list_display = ("ticket", "actor", "action", "created_at")
    search_fields = ("ticket__ticket_number", "action", "details")
    list_filter = ("created_at",)
