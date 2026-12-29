from django.shortcuts import render, get_object_or_404
from .models import Product, Category, Order, OrderItem
from django.shortcuts import redirect
from .forms import RegisterForm, EditProfileForm
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST


def index(request):
    products = Product.objects.order_by('?')  # або order_by('?')
    categories = Category.objects.all()

    return render(request, 'index.html', {
        'products': products,
        'categories': categories,
    })


def category_page(request, category_id):
    current_category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=current_category)
    categories = Category.objects.all()

    return render(request, 'index.html', {
        'products': products,
        'categories': categories,
        'current_category': category_id,
    })

def product_detail(request, product_id):
    products = get_object_or_404(Product, id=product_id)
    categories = Category.objects.all()
    return render(request, 'product_detail.html', {
        'products': products,
        'categories': categories,
    })

def register(request):
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            auth_login(request, user)

            messages.success(request, 'Реєстрацію успішно завершено!')
            return redirect('profile')

    return render(request, 'register.html', {'form': form})

@login_required
def profile(request):
    return render(request, 'profile.html', {
        'user': request.user,
    })


def user_login(request):
    form = AuthenticationForm()

    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            return redirect('profile')

    return render(request, 'login.html', {'form': form})


@require_POST
def user_logout(request):
    auth_logout(request)
    return redirect('home')


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = EditProfileForm(request.POST, instance=request.user)

        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = EditProfileForm(instance=request.user)

    return render(request, 'edit_profile.html', {'form': form})


@require_POST
def add_to_cart(request, product_id):
    if not request.user.is_authenticated:
        messages.warning(request, 'Щоб додати товар до кошика, потрібно увійти або зареєструватися.')
        return redirect('product_detail', product_id=int(product_id))
    cart = request.session.get('cart', {})
    product_id = str(product_id)
    cart[product_id] = cart.get(product_id, 0) + 1
    request.session['cart'] = cart

    return redirect('product_detail', product_id=int(product_id))


def cart_view(request):
    if not request.user.is_authenticated:
        return render(request, 'cart.html', {'products': [], 'categories': Category.objects.all(), 'total_price': 0})
    cart = request.session.get('cart', {})
    products = Product.objects.filter(pk__in=cart.keys())
    categories = Category.objects.all()
    total_price = 0
    for product in products:
        product.quantity = cart.get(str(product.id), 0)
        total_price += product.quantity * product.price
    return render(request, 'cart.html', {'products': products, 'categories': categories, 'total_price': total_price})


@require_POST
def cart_delete(request, product_id):
    if not request.user.is_authenticated:
        messages.warning(request, 'Щоб зменшити кількість товару, потрібно увійти або зареєструватися')
        return redirect('cart')
    cart = request.session.get('cart', {})
    product_id = str(product_id)
    if product_id in cart:
        if cart[product_id] > 1:
            cart[product_id] = cart.get(product_id, 0) - 1
            request.session['cart'] = cart
        elif cart[product_id] == 1:
            del cart[product_id]
            request.session['cart'] = cart

    return redirect('cart')


@require_POST
def cart_add(request, product_id):
    if not request.user.is_authenticated:
        messages.warning(request, 'Щоб збільшити кількість товару, потрібно увійти або зареєструватися')
        return redirect('cart')
    cart = request.session.get('cart', {})
    product_id = str(product_id)
    if product_id in cart:
        cart[product_id] = cart.get(product_id, 0) + 1
        request.session['cart'] = cart

    return redirect('cart')


@require_POST
def cart_clear(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Щоб очистити кошик, потрібно увійти або зареєструватися')
        return redirect('cart')

    request.session.pop('cart', None)
    return redirect('cart')


def checkout(request):
    if not request.user.is_authenticated:
        return redirect('home')
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('cart')

    products = Product.objects.filter(pk__in=cart.keys())

    total_price = 0
    for product in products:
        product.quantity = cart.get(str(product.id), 0)
        total_price += product.quantity * product.price

    if request.method == 'POST':
        f_name = request.POST.get('first_name', '')
        l_name = request.POST.get('last_name', '')
        telephone = request.POST.get('phone', '')
        delivery = request.POST.get('delivery_address', '')

        has_error = False
        if len(f_name) > 25:
            messages.error(request, "Ім'я не повинно перевищувати 25 символів.")
            has_error = True

        if len(l_name) > 25:
            messages.error(request, "Прізвище не повинно перевищувати 25 символів.")
            has_error = True

        if len(telephone) > 20:
            messages.error(request, "Номер телефону не повинен перевищувати 20 символів.")
            has_error = True

        if len(delivery) > 70:
            messages.error(request, "Номер відділення не повинен перевищувати 70 символів.")
            has_error = True

        if has_error:
            return render(request, 'checkout.html', {
                'products': products,
                'total_price': total_price
            })

        new_order = Order.objects.create(user=request.user, total_price=total_price, first_name=f_name, last_name=l_name, phone=telephone, delivery_address=delivery)

        for product in products:
            product_info = OrderItem.objects.create(order=new_order, product=product, quantity=product.quantity, price=product.price)

        request.session.pop('cart', None)
        messages.success(request, 'Замовлення успішно оформлено!')
        return redirect('home')

    return render(request, 'checkout.html', {'products': products, 'total_price': total_price})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    for order in orders:
        for item in order.items.all():
            item.calculation = item.quantity * item.price

    return render(request, 'my_orders.html', {'orders': orders})