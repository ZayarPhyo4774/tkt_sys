from accounts.models import Profile


def user_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return Profile.Role.ADMIN
    return getattr(getattr(user, "profile", None), "role", Profile.Role.CUSTOMER)


def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user_role(user) == Profile.Role.ADMIN)


def is_agent(user):
    return user.is_authenticated and (user.is_staff or user_role(user) in {Profile.Role.ADMIN, Profile.Role.AGENT})


def can_view_ticket(user, ticket):
    return is_agent(user) or ticket.created_by_id == user.id or ticket.assigned_to_id == user.id


def can_edit_ticket(user, ticket):
    return is_agent(user) or (ticket.created_by_id == user.id and ticket.status not in {"closed", "resolved"})

# change status permissions
def can_change_status(user, ticket):
    return is_agent(user) or ticket.assigned_to_id == user.id