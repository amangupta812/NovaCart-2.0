from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountsAuthTests(TestCase):
    def test_register(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'email': 'newuser@example.com',
                'username': 'newuser',
                'phone': '9876543210',
                'password1': 'StrongPass123!',
                'password2': 'StrongPass123!',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())

    def test_login(self):
        User.objects.create_user(
            username='tester',
            email='tester@example.com',
            password='StrongPass123!',
        )
        response = self.client.post(
            reverse('accounts:login'),
            {'username': 'tester@example.com', 'password': 'StrongPass123!'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
