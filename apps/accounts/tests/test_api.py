from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User, UserCompany
from apps.companies.models import Company


class LoginAPITests(APITestCase):
    def test_accepts_email_with_mixed_case(self):
        company = Company.objects.create(name="Loja 1")
        user = User.objects.create_user(
            email="mixedcase@example.com",
            password="secret123",
            name="Usuario Login",
        )
        UserCompany.objects.create(
            user=user,
            company=company,
            profile=UserCompany.Profile.ADMIN,
        )

        response = self.client.post(
            "/api/v1/auth/login/",
            {"email": "MixedCase@Example.com", "password": "secret123"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIs(response.data["success"], True)
        self.assertEqual(response.data["data"]["user"]["email"], user.email)
        self.assertIn("access", response.data["data"]["tokens"])
        self.assertIn("refresh", response.data["data"]["tokens"])
