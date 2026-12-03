from typing import ClassVar

from django import forms


class PaymentForm(forms.Form):
    PAYMENT_CHOICES: ClassVar[list[tuple[str, str]]] = [
        ("pix", "PIX"),
        ("credit_card", "Cartão de Crédito"),
        ("boleto", "Boleto Bancário"),
    ]

    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES,
        widget=forms.RadioSelect,
        error_messages={
            "required": (
                "Nenhum método de pagamento foi selecionado. "
                "Por favor, tente novamente."
            )
        },
    )

    @property
    def payment_method_label(self) -> str:
        selected = str(self.cleaned_data.get("payment_method") or "")
        return dict(self.PAYMENT_CHOICES).get(selected, "")
