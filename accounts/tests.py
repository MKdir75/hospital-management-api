from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from .models import User


class UserRegistrationTests(APITestCase):

    def setUp(self):
        self.register_url = reverse("accounts:register")

        self.valid_payload = {
            "username": "testpatient",
            "email": "patient@example.com",
            "password": "StrongPassword@2026",
            "first_name": "Test",
            "last_name": "Patient",
        }

    def test_patient_registration_success(self):

        response = self.client.post(
            self.register_url,
            self.valid_payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        user = User.objects.get(
            email="patient@example.com"
        )

        self.assertEqual(user.role, User.Role.PATIENT)

        self.assertTrue(
            user.check_password("StrongPassword@2026")
        )

        self.assertNotIn("password", response.data)

    def test_registration_cannot_assign_admin_role(self):

        payload = {
            **self.valid_payload,
            "email": "another@example.com",
            "username": "anotherpatient",
            "role": "ADMIN",
        }

        response = self.client.post(
            self.register_url,
            payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        user = User.objects.get(
            email="another@example.com"
        )

        self.assertEqual(user.role, User.Role.PATIENT)

    def test_registration_rejects_duplicate_email(self):

        User.objects.create_user(
            email="patient@example.com",
            username="existingpatient",
            password="StrongPassword@2026",
        )

        response = self.client.post(
            self.register_url,
            self.valid_payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )


class UserProfileTests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="profile@example.com",
            username="profilepatient",
            password="StrongPassword@2026",
            first_name="Profile",
        )

        self.client = APIClient()

        self.client.force_authenticate(
            user=self.user
        )

        self.profile_url = reverse("accounts:profile")

    def test_authenticated_user_can_view_profile(self):

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["email"],
            "profile@example.com",
        )

    def test_user_can_update_own_profile(self):

        response = self.client.patch(
            self.profile_url,
            {"first_name": "Updated"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertEqual(
            self.user.first_name,
            "Updated",
        )

    def test_user_cannot_change_own_role(self):

        response = self.client.patch(
            self.profile_url,
            {"role": "ADMIN"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertEqual(
            self.user.role,
            User.Role.PATIENT,
        )

    def test_unauthenticated_user_cannot_view_profile(self):

        self.client.force_authenticate(user=None)

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
