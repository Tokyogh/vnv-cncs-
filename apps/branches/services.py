from django.db import transaction
from apps.audit.services import audit_log


@transaction.atomic
def create_branch(*, actor, form):
    branch = form.save()
    audit_log(
        user=actor,
        action="branches.branch.create",
        target=branch,
        after={"company_id": branch.company_id, "code": branch.code, "branch_type": branch.branch_type},
    )
    return branch


@transaction.atomic
def update_branch(*, actor, branch, form):
    before = {
        "company_id": branch.company_id,
        "name": branch.name,
        "code": branch.code,
        "branch_type": branch.branch_type,
        "city": branch.city,
        "is_active": branch.is_active,
        "is_public": branch.is_public,
    }
    branch = form.save()
    after = {
        "company_id": branch.company_id,
        "name": branch.name,
        "code": branch.code,
        "branch_type": branch.branch_type,
        "city": branch.city,
        "is_active": branch.is_active,
        "is_public": branch.is_public,
    }
    audit_log(user=actor, action="branches.branch.update", target=branch, before=before, after=after)
    return branch
