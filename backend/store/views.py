from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Product, Cart, Order
from .serializers import ProductSerializer, CartSerializer, OrderSerializer
import razorpay
from django.conf import settings
from django.http import HttpResponse
from django.core.mail import send_mail
from openai import OpenAI


# -------------------------------
# HOME
# -------------------------------
def home(request):
    return HttpResponse("Store API is running 🚀")


# -------------------------------
# PRODUCTS
# -------------------------------
@api_view(['GET'])
def get_products(request):
    products = Product.objects.all()
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


# -------------------------------
# ADD TO CART
# -------------------------------
@api_view(['POST'])
def add_to_cart(request):
    try:
        product_id = request.data.get("product")
        quantity = int(request.data.get("quantity", 1))

        if not product_id:
            return Response({"error": "Product ID required"}, status=400)

        if quantity < 1:
            quantity = 1

        product = Product.objects.get(id=product_id)

        cart_item, created = Cart.objects.get_or_create(
            product=product,
            defaults={"quantity": quantity}
        )

        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        serializer = CartSerializer(cart_item)

        return Response({
            "message": "Product added to cart",
            "data": serializer.data
        })

    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)
    except Exception as e:
        return Response({"error": str(e)}, status=500)


# -------------------------------
# VIEW CART
# -------------------------------
@api_view(['GET'])
def view_cart(request):
    cart_items = Cart.objects.select_related('product').all()
    serializer = CartSerializer(cart_items, many=True)

    total = sum(item.product.price * item.quantity for item in cart_items)

    return Response({
        "cart_items": serializer.data,
        "total_amount": total
    })


# -------------------------------
# PLACE ORDER
# -------------------------------
@api_view(['POST'])
def place_order(request):
    cart_items = Cart.objects.all()

    if cart_items.count() == 0:
        return Response({"message": "Cart is empty"}, status=400)

    total = sum(item.product.price * item.quantity for item in cart_items)

    order = Order.objects.create(
        total_amount=total,
        customer_name=request.data.get("customer_name", ""),
        phone=request.data.get("phone", ""),
        address=request.data.get("address", ""),
        delivery_type=request.data.get("delivery_type", "standard"),
        payment_method=request.data.get("payment_method", "cod"),
        latitude=request.data.get("latitude"),
        longitude=request.data.get("longitude"),
        status="placed"
    )

    cart_items.delete()

    return Response({
        "message": "Order placed successfully",
        "order_id": order.id,
        "total_amount": total,
        "payment_method": order.payment_method,
        "status": order.status
    })

# -------------------------------
# TRACK ORDER
# -------------------------------
@api_view(['GET'])
def track_order(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=404)


# -------------------------------
# RECOMMENDED PRODUCTS
# -------------------------------
@api_view(['GET'])
def recommended_products(request):
    products = Product.objects.order_by('?')[:4]
    serializer = ProductSerializer(products, many=True)

    return Response({
        "recommended_products": serializer.data
    })


# -------------------------------
# PAYMENT
# -------------------------------
@api_view(['POST'])
def create_payment(request):
    amount = request.data.get("amount")

    if not amount:
        return Response({"error": "Amount required"}, status=400)

    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY, settings.RAZORPAY_SECRET)
    )

    order = client.order.create({
        "amount": int(amount) * 100,
        "currency": "INR",
        "payment_capture": 1
    })

    return Response(order)


# -------------------------------
# CART ACTIONS
# -------------------------------
@api_view(['POST'])
def increase_quantity(request, cart_id):
    try:
        cart = Cart.objects.get(id=cart_id)
        cart.quantity += 1
        cart.save()
        return Response({"message": "Quantity increased"})
    except Cart.DoesNotExist:
        return Response({"error": "Item not found"}, status=404)


@api_view(['POST'])
def decrease_quantity(request, cart_id):
    try:
        cart = Cart.objects.get(id=cart_id)

        if cart.quantity > 1:
            cart.quantity -= 1
            cart.save()
        else:
            cart.delete()

        return Response({"message": "Quantity decreased"})

    except Cart.DoesNotExist:
        return Response({"error": "Item not found"}, status=404)


@api_view(['DELETE'])
def remove_cart_item(request, cart_id):
    try:
        cart = Cart.objects.get(id=cart_id)
        cart.delete()
        return Response({"message": "Item removed"})
    except Cart.DoesNotExist:
        return Response({"error": "Item not found"}, status=404)


@api_view(['GET'])
def cart_count(request):
    count = Cart.objects.count()
    return Response({"count": count})


# -------------------------------
# CONTACT EMAIL
# -------------------------------
@api_view(['POST'])
def contact_message(request):
    try:
        name = request.data.get("name", "").strip()
        email = request.data.get("email", "").strip()
        subject = request.data.get("subject", "").strip()
        message = request.data.get("message", "").strip()

        if not name or not email or not subject or not message:
            return Response({"error": "All fields are required"}, status=400)

        full_message = f"""
New Contact Message

Name: {name}
Email: {email}
Subject: {subject}

Message:
{message}
"""

        send_mail(
            subject=f"Contact: {subject}",
            message=full_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[settings.EMAIL_HOST_USER],
            fail_silently=False,
        )

        return Response({"message": "Message sent successfully"})

    except Exception as e:
        return Response({"error": str(e)}, status=500)


# -------------------------------
# AI CHATBOT
# -------------------------------
@api_view(['POST'])
def ai_chatbot(request):
    try:
        user_message = request.data.get("message", "").strip()

        if not user_message:
            return Response({"reply": "Please type a message."}, status=400)

        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        system_prompt = """
You are Gro Shop AI, a helpful grocery shopping assistant.
You help users with:
- grocery products
- fruits and vegetables
- cart guidance
- delivery and payment information
- healthy food suggestions
- shopping recommendations

Keep answers short, helpful, and friendly.
If the question is unrelated, politely guide the user back to grocery/shopping topics.
"""

        response = client.responses.create(
            model="gpt-4.1-mini",
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )

        reply = response.output_text

        return Response({"reply": reply})

    except Exception as e:
        return Response(
            {"reply": f"Chatbot error: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# -------------------------------
# SIMPLE FALLBACK CHATBOT
# -------------------------------
@api_view(['POST'])
def chatbot_reply(request):
    message = request.data.get("message", "").lower().strip()

    if not message:
        return Response({"reply": "Please type something 😊"})

    if "hello" in message or "hi" in message:
        reply = "Hello 👋 Welcome to Gro Shop! How can I help you?"

    elif "fruit" in message:
        reply = "We have apples 🍎, bananas 🍌, mangoes 🥭 and more fresh fruits."

    elif "vegetable" in message:
        reply = "Fresh vegetables like tomatoes 🍅, potatoes 🥔 and greens are available."

    elif "delivery" in message:
        reply = "Delivery takes around 10–30 minutes 🚚"

    elif "payment" in message:
        reply = "We accept UPI, cards 💳 and cash on delivery."

    elif "cart" in message:
        reply = "You can manage items from your cart page 🛒"

    elif "order" in message:
        reply = "You can place your order after adding items to cart."

    else:
        reply = "Sorry 😅 I didn't understand. Try asking about products, delivery, or payment."


    return Response({"reply": reply})
# -------------------------------
# UPDATE ORDER STATUS
# -------------------------------
@api_view(['POST'])
def update_order_status(request, order_id):
    try:
        order = Order.objects.get(id=order_id)

        new_status = request.data.get("status")

        valid_status = [
            "placed",
            "confirmed",
            "packed",
            "out_for_delivery",
            "delivered"
        ]

        if new_status not in valid_status:
            return Response({"error": "Invalid status"}, status=400)

        order.status = new_status
        order.save()

        return Response({
            "message": "Order status updated",
            "status": order.status
        })

    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=404)