from .base import *  # noqa: F403


DEBUG = False
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

DATABASES["default"]["NAME"] = env("POSTGRES_TEST_DB", "test_pdv")  # noqa: F405
