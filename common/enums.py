from enum import StrEnum


class UserProfile(StrEnum):
    ADMIN = "admin"
    MANAGER = "gerente"
    SELLER = "vendedor"
