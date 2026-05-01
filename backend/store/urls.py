from django.urls import path
from . import views

urlpatterns = [

    # -----------------------------
    # HOME
    # -----------------------------
    path('', views.home, name='home'),

    # -----------------------------
    # PRODUCTS
    # -----------------------------
    path('products/', views.get_products, name='get_products'),
    path('recommend/', views.recommended_products, name='recommended_products'),

    # -----------------------------
    # CART
    # -----------------------------
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/count/', views.cart_count, name='cart_count'),

    path('cart/increase/<int:cart_id>/', views.increase_quantity, name='increase_quantity'),
    path('cart/decrease/<int:cart_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('cart/remove/<int:cart_id>/', views.remove_cart_item, name='remove_cart_item'),

    # -----------------------------
    # ORDERS
    # -----------------------------
    path('order/', views.place_order, name='place_order'),
    path('track-order/<int:order_id>/', views.track_order, name='track_order'),
    path('order-status/<int:order_id>/', views.update_order_status, name='update_order_status'),

    # -----------------------------
    # CONTACT
    # -----------------------------
    path('contact/', views.contact_message, name='contact_message'),

    # -----------------------------
    # CHATBOT
    # -----------------------------
    path('chatbot/', views.ai_chatbot, name='ai_chatbot'),
    path('chatbot/fallback/', views.chatbot_reply, name='chatbot_reply'),

    # -----------------------------
    # PAYMENT
    # -----------------------------
    path('payment/', views.create_payment, name='create_payment'),
]