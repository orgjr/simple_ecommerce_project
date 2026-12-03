from django.test import TestCase

from customer.forms import LoginForm
from order.forms import PaymentForm


class LoginFormTests(TestCase):
    def test_widgets_receive_bootstrap_classes_and_placeholders(self):
        form = LoginForm()

        self.assertEqual(form.fields["username"].widget.attrs["class"], "form-control")
        self.assertEqual(form.fields["username"].widget.attrs["placeholder"], "Usuário")
        self.assertEqual(form.fields["password"].widget.attrs["class"], "form-control")
        self.assertEqual(form.fields["password"].widget.attrs["placeholder"], "Senha")


class PaymentFormTests(TestCase):
    def test_accepts_all_payment_choices(self):
        for method in ("pix", "credit_card", "boleto"):
            with self.subTest(method=method):
                form = PaymentForm(data={"payment_method": method})
                self.assertTrue(form.is_valid())

    def test_rejects_unknown_payment_method(self):
        form = PaymentForm(data={"payment_method": "cheque"})

        self.assertFalse(form.is_valid())
        self.assertIn("payment_method", form.errors)

    def test_uses_custom_required_error_message(self):
        form = PaymentForm(data={})

        self.assertFalse(form.is_valid())
        self.assertEqual(
            form.errors["payment_method"],
            ["Nenhum método de pagamento foi selecionado. Por favor, tente novamente."],
        )

    def test_payment_method_label_maps_choice(self):
        form = PaymentForm(data={"payment_method": "credit_card"})
        form.is_valid()

        self.assertEqual(form.payment_method_label, "Cartão de Crédito")
