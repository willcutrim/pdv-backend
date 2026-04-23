from django.test import TestCase

from apps.accounts import services
from apps.accounts.models import User, UserCompany
from apps.companies.models import Company


class UpdateUserServiceTests(TestCase):
    def test_reactivates_user_when_membership_is_reactivated(self):
        company = Company.objects.create(name="Loja 1")
        user = User.objects.create_user(
            email="reactivate@example.com",
            password="secret123",
            name="Usuario Reativado",
            is_active=False,
        )
        membership = UserCompany.objects.create(
            user=user,
            company=company,
            profile=UserCompany.Profile.SELLER,
            is_active=False,
        )

        updated_membership = services.update_user(
            membership=membership,
            data={"membership_is_active": True},
        )

        user.refresh_from_db()
        self.assertIs(updated_membership.is_active, True)
        self.assertIs(user.is_active, True)
