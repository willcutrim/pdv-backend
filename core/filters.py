from django.db.models import Q


def apply_search(queryset, search: str | None, fields: list[str]):
    if not search:
        return queryset

    condition = Q()
    for field in fields:
        condition |= Q(**{f"{field}__icontains": search})
    return queryset.filter(condition)
