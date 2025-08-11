from django.urls import path
from .views import HomeView, OrderCreateView, ContactView, SignupView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('order/new/', OrderCreateView.as_view(), name='order-new'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('accounts/signup/', SignupView.as_view(), name='signup'),
]
