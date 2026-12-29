from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Patient


class ClinicOpsSecurityTests(TestCase):
    def setUp(self):
        # Do alag clinic owners banate hain
        self.clinic_a = User.objects.create_user(username='clinic_a', password='StrongPassword123!')
        self.clinic_b = User.objects.create_user(username='clinic_b', password='StrongPassword123!')

        # Clinic A ka patient
        self.patient = Patient.objects.create(
            owner=self.clinic_a,
            name='Rohan Sharma',
            age=30,
            phone='9876543210'
        )
        self.delete_url = reverse('delete_patient', args=[self.patient.id])

    def test_other_clinic_cannot_delete_patient(self):
        """IDOR check: Clinic B, Clinic A ka patient delete nahi kar sakti (404)."""
        self.client.login(username='clinic_b', password='StrongPassword123!')
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Patient.objects.filter(id=self.patient.id).exists())

    def test_get_request_cannot_delete_patient(self):
        """@require_POST check: GET request par delete block hona chahiye (405)."""
        self.client.login(username='clinic_a', password='StrongPassword123!')
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Patient.objects.filter(id=self.patient.id).exists())

    def test_owner_can_delete_own_patient_via_post(self):
        """Happy path: Owner khud ka patient POST se delete kar sakta hai."""
        self.client.login(username='clinic_a', password='StrongPassword123!')
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Patient.objects.filter(id=self.patient.id).exists())

    def test_weak_password_rejected_on_register(self):
        """validate_password check: '123' jaise weak password se account nahi banna chahiye."""
        response = self.client.post(reverse('register'), {
            'username': 'weakuser',
            'password': '123',
            'confirm_password': '123',
        })
        self.assertFalse(User.objects.filter(username='weakuser').exists())