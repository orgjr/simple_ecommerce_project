from django.test import TestCase

from customer.models import Customer


class AdminCreationIntegrationTests(TestCase):
    def setUp(self):
        self.password = "senha-admin-123"
        self.admin = Customer.objects.create_superuser(
            username="admin", email="admin@example.com", password=self.password
        )

    def test_admin_creation_sets_superuser_flags(self):
        self.assertTrue(self.admin.is_staff)
        self.assertTrue(self.admin.is_superuser)
        self.assertTrue(self.admin.is_active)

    def test_admin_creation_stores_hashed_password(self):
        self.assertNotEqual(self.admin.password, self.password)
        self.assertTrue(self.admin.check_password(self.password))

    def test_admin_creation_can_authenticate(self):
        self.assertTrue(self.client.login(username="admin", password=self.password))
