import stripe
from django.conf import settings
from django.urls import reverse 
from payments import PaymentError
from payments.stripe import StripeProviderV3 as Base

class StripeProviderV3(Base):
    def get_failure_url(self, payment):
        url = f"{settings.PAYMENT_HOST}{payment.get_failure_url()}"
        if settings.PAYMENT_USES_SSL:
            return f"https://{url}"
        return f"http://{url}"

    def get_success_url(self, payment):
        url = f"{settings.PAYMENT_HOST}{payment.get_success_url()}"
        if settings.PAYMENT_USES_SSL:
            return f"https://{url}"
        return f"http://{url}"

    def create_session(self, payment):
        """Makes the call to Stripe to create the Checkout Session"""
        if not payment.transaction_id:
            stripe.api_key = self.api_key
            session_data = {
                "line_items": self.get_line_items(payment),
                "mode": "payment",
                "success_url": self.get_success_url(payment),
                "cancel_url": self.get_failure_url(payment),
                "client_reference_id": payment.token if self.use_token else payment.pk,
            }
            # Patch session with billing email if exists
            if payment.billing_email:
                session_data.update({"customer_email": payment.billing_email})

            # Patch session with billing name
            if payment.billing_first_name or payment.billing_last_name:
                session_data.update(
                    {
                        "metadata": {
                            "customer_name": f"{payment.billing_first_name} "
                            f"{payment.billing_last_name}"
                        }
                    }
                )
            try:
                return stripe.checkout.Session.create(**session_data)
            except stripe.error.StripeError as e:
                # Payment has been declined by Stripe, check Stripe Dashboard
                raise PaymentError(e) from e
        else:
            raise PaymentError("This payment has already been processed.")
