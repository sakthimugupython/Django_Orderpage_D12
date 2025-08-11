from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView
from django.views.generic.edit import FormView
from django.urls import reverse_lazy
from django.contrib.auth.forms import UserCreationForm

from .models import Order
from .forms import OrderForm, CustomerContactForm


class HomeView(LoginRequiredMixin, ListView):
    template_name = 'shop/home.html'
    context_object_name = 'orders'

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')


class OrderCreateView(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = 'shop/order_form.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        # send confirmation email to user
        try:
            send_mail(
                subject=f"Order Confirmation - {self.object.order_id}",
                message=(
                    f"Hello {self.request.user.username},\n\n"
                    f"Thank you for your order.\n"
                    f"Order ID: {self.object.order_id}\n"
                    f"Total Amount: {self.object.total_amount}\n\n"
                    f"We will notify you on status updates."
                ),
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
                recipient_list=[self.request.user.email] if self.request.user.email else [],
                fail_silently=True,
            )
        except Exception:
            pass
        messages.success(self.request, 'Order placed successfully. A confirmation email has been sent.')
        return response


class ContactView(LoginRequiredMixin, FormView):
    template_name = 'shop/contact.html'
    form_class = CustomerContactForm
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        admin_email = getattr(settings, 'ADMIN_EMAIL', '')
        if admin_email:
            send_mail(
                subject=f"Customer Query from {self.request.user.username}: {form.cleaned_data['subject']}",
                message=form.cleaned_data['message'],
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
                recipient_list=[admin_email],
                fail_silently=True,
            )
        messages.success(self.request, 'Your message has been sent to support.')
        return super().form_valid(form)


class SignupView(FormView):
    template_name = 'registration/signup.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Account created. Please log in.')
        return super().form_valid(form)
