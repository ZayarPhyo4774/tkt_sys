from rest_framework import serializers, viewsets

from tickets.models import Ticket, TicketCategory
from tickets.permissions import is_agent


class TicketCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketCategory
        fields = ["id", "name", "description", "is_active"]


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = [
            "id",
            "ticket_number",
            "title",
            "description",
            "category",
            "priority",
            "status",
            "created_by",
            "assigned_to",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["ticket_number", "created_by", "created_at", "updated_at"]


class TicketViewSet(viewsets.ModelViewSet):
    serializer_class = TicketSerializer
    filterset_fields = ["status", "priority", "category", "assigned_to"]
    search_fields = ["ticket_number", "title", "description"]

    def get_queryset(self):
        if is_agent(self.request.user):
            return Ticket.objects.all()
        return Ticket.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
