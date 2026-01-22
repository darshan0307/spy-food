from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from .models import *
from django.contrib.auth.models import User

# Create your views here.

# @login_required
def home(request):
    return render(request,"index.html")

def menu(request):
    foods = Food.objects.all()

    # cart data for menu UI
    if request.user.is_authenticated:
        cart_obj = Cart.objects.filter(user=request.user).first()
        cart = {}
        if cart_obj:
            for item in CartItem.objects.filter(cart=cart_obj):
                cart[str(item.course.id)] = item.quantity
    else:
        cart = request.session.get('cart', {})

    return render(request, 'menu.html', {
        'foods': foods,
        'cart': cart
    })

    
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import render, redirect

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')

        messages.error(request, "Invalid username or password")
        return redirect('login')

    return render(request, 'login.html')

    
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('signup')

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('signup')

        CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Account created successfully. Please sign in.")
        return redirect('login')

    return render(request,'signup.html')

def add_food(request):
    if request.method == 'POST':
        name = request.POST.get('title')   # coming from HTML
        description = request.POST.get('full_description')
        price_original = request.POST.get('price_original')
        price_discounted = request.POST.get('price_discounted') or None
        image = request.FILES.get('image')

        Food.objects.create(
            name=name,
            description=description,
            price_original=price_original,
            price_discounted=price_discounted,
            image=image
        )

        messages.success(request, "Food added successfully")
        return redirect('home')

    return render(request, 'add_food.html')


def add_to_cart(request, course_id):
    course = Food.objects.filter(id=course_id).first()
    if not course:
        return redirect('course_list')
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)

        item, created = CartItem.objects.get_or_create(cart=cart, course=course)
        if not created:
            item.quantity += 1
        item.save()
        session_cart = request.session.get('cart')
        if session_cart:
            for cid, qty in session_cart.items():
                c = Food.objects.filter(id=cid).first()
                if not c:
                    continue
                i, created = CartItem.objects.get_or_create(cart=cart, course=c)
                if not created:
                    i.quantity += qty
                else:
                    i.quantity = qty
                i.save()
            del request.session['cart']

        return redirect('cart_page')

    # ---------- SESSION CART ----------
    cart = request.session.get('cart', {})
    cid = str(course.id)

    if cid in cart:
        cart[cid] += 1
    else:
        cart[cid] = 1

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart_page')

def cart_page(request):
    cart_items = []
    total_items = 0
    total_price = 0

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            for item in CartItem.objects.filter(cart=cart):
                price = item.course.price_discounted or 0
                subtotal = price * item.quantity
                cart_items.append({
                    "course": item.course,
                    "quantity": item.quantity,
                    "price": price,
                    "subtotal": subtotal
                })
                total_items += item.quantity
                total_price += subtotal
    else:
        session_cart = request.session.get('cart', {})
        for cid, qty in session_cart.items():
            course = Food.objects.filter(id=cid).first()
            if not course:
                continue
            price = course.price_discounted or 0
            subtotal = price * qty
            cart_items.append({
                "course": course,
                "quantity": qty,
                "price": price,
                "subtotal": subtotal
            })
            total_items += qty
            total_price += subtotal

    return render(request, "cart.html", {
        "cart_items": cart_items,
        "total_items": total_items,
        "total_price": total_price
    })

def update_cart(request, course_id, action):
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if not cart:
            return redirect('cart_page')

        item = CartItem.objects.filter(cart=cart, course_id=course_id).first()
        if not item:
            return redirect('cart_page')

        if action == 'inc':
            item.quantity += 1
        elif action == 'dec':
            if item.quantity > 1:
                item.quantity -= 1
            else:
                item.delete()
                return redirect('cart_page')
        elif action == 'remove':
            item.delete()
            return redirect('cart_page')

        item.save()
    else:
        cart = request.session.get('cart', {})
        cid = str(course_id)

        if action == 'inc':
            cart[cid] += 1
        elif action == 'dec':
            if cart[cid] > 1:
                cart[cid] -= 1
            else:
                del cart[cid]
        elif action == 'remove':
            del cart[cid]

        request.session['cart'] = cart
        request.session.modified = True

    return redirect('cart_page')

def checkout_page(request):
    cart_items = []
    total_items = 0
    total_price = 0

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            for item in CartItem.objects.filter(cart=cart):
                price = item.course.price_discounted or 0
                subtotal = price * item.quantity
                cart_items.append({
                    "course": item.course,
                    "quantity": item.quantity,
                    "price": price,
                    "subtotal": subtotal
                })
                total_items += item.quantity
                total_price += subtotal
    else:
        session_cart = request.session.get('cart', {})
        for cid, qty in session_cart.items():
            course = Food.objects.filter(id=cid).first()
            if not course:
                continue
            price = course.price_discounted or 0
            subtotal = price * qty
            cart_items.append({
                "course": course,
                "quantity": qty,
                "price": price,
                "subtotal": subtotal
            })
            total_items += qty
            total_price += subtotal

    return render(request, "checkout.html", {
        "cart_items": cart_items,
        "total_items": total_items,
        "total_price": total_price
    })

    
def logout_view(request):
    return redirect('signup')

@login_required(login_url='login')
def confirm_order(request):
    cart = Cart.objects.filter(user=request.user).first()
    if cart:
        cart.cartitem_set.all().delete()
    return render(request, "order_success.html")
