from django.db import models

from core.querysets import ActiveQuerySet, CompanyScopedQuerySet


class ActiveManager(models.Manager.from_queryset(ActiveQuerySet)):
    pass


class CompanyScopedManager(models.Manager.from_queryset(CompanyScopedQuerySet)):
    pass
