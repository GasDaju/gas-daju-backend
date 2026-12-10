from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

User = get_user_model()


class ProfileUpdateTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='0712345678',
            email='old@example.com',
            phone_number='0712345678',
            password='OldPass123!',
            role=User.Role.CUSTOMER,
            full_name='Old Name',
            location='Old Town',
        )
        self.client.force_authenticate(self.user)

    def test_patch_profile_only(self):
        response = self.client.patch(
            reverse('profile'),
            {'full_name': 'New Name', 'location': 'New Town'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['full_name'], 'New Name')
        self.assertEqual(response.data['location'], 'New Town')
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('OldPass123!'))

    def test_patch_password_and_profile_together(self):
        response = self.client.patch(
            reverse('profile'),
            {
                'full_name': 'New Name',
                'old_password': 'OldPass123!',
                'new_password': 'NewPass456!',
                'confirm_password': 'NewPass456!',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['full_name'], 'New Name')
        self.user.refresh_from_db()
        self.assertEqual(self.user.full_name, 'New Name')
        self.assertTrue(self.user.check_password('NewPass456!'))

    def test_wrong_current_password_changes_nothing(self):
        response = self.client.patch(
            reverse('profile'),
            {
                'full_name': 'New Name',
                'old_password': 'WrongPass123!',
                'new_password': 'NewPass456!',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.user.refresh_from_db()
        self.assertEqual(self.user.full_name, 'Old Name')
        self.assertTrue(self.user.check_password('OldPass123!'))

    def test_mismatched_confirm_password_rejected(self):
        response = self.client.patch(
            reverse('profile'),
            {
                'old_password': 'OldPass123!',
                'new_password': 'NewPass456!',
                'confirm_password': 'Different456!',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('OldPass123!'))

    def test_change_password_endpoint_updates_profile_too(self):
        response = self.client.post(
            reverse('change-password'),
            {
                'current_password': 'OldPass123!',
                'new_password': 'NewPass456!',
                'email': 'new@example.com',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['email'], 'new@example.com')
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewPass456!'))

    def test_change_password_endpoint_requires_new_password(self):
        response = self.client.post(
            reverse('change-password'),
            {'old_password': 'OldPass123!', 'full_name': 'New Name'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.user.refresh_from_db()
        self.assertEqual(self.user.full_name, 'Old Name')

    def test_phone_change_syncs_username(self):
        response = self.client.patch(
            reverse('profile'),
            {'phone_number': '0798765432'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, '0798765432')
