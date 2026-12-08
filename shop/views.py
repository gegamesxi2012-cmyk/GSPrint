from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import OrderForm, ProductForm
from .models import Order, Product
from .permissions import superuser_required


# ---------- Public storefront ----------
def index(request):
    q = request.GET.get("q", "").strip()
    cat = request.GET.get("cat", "")
    products = Product.objects.filter(is_active=True)
    if cat in dict(Product.Category.choices):
        products = products.filter(category=cat)
    else:
        cat = ""
    if q:
        products = products.filter(Q(title__icontains=q) | Q(description__icontains=q))
    return render(request, "shop/index.html", {
        "products": products, "q": q, "cat": cat, "categories": Product.Category.choices,
    })


def detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    if request.method == "POST":
        form = OrderForm(request.POST, product=product)
        if form.is_valid():
            order = form.save(commit=False)
            order.product, order.product_title = product, product.title
            order.save()
            messages.success(request, "მადლობა! შეკვეთა მიღებულია, მალე დაგიკავშირდებით.")
            return redirect(product.get_absolute_url() + "#order")
    else:
        form = OrderForm(product=product)

    msg = f"გამარჯობა! მაინტერესებს მოდელი „{product.title}“ ({product.price:.0f} ₾). {request.build_absolute_uri(product.get_absolute_url())}"
    return render(request, "shop/detail.html", {
        "product": product, "form": form,
        "whatsapp_url": f"https://wa.me/{settings.WHATSAPP_NUMBER}?text={quote(msg)}",
        "instagram_url": f"https://ig.me/m/{settings.INSTAGRAM_USERNAME}",
        "related": Product.objects.filter(is_active=True, category=product.category).exclude(pk=product.pk)[:4],
    })


# ---------- Owner area (superusers only) ----------
@superuser_required
def dashboard(request):
    tab = request.GET.get("tab", "orders")
    orders = Order.objects.select_related("product")
    return render(request, "shop/orders_dashboard.html", {
        "tab": tab, "orders": orders,
        "new_count": orders.filter(is_completed=False).count(),
        "products": Product.objects.all(),
    })


@superuser_required
def upload(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        p = form.save()
        messages.success(request, f"„{p.title}“ გამოქვეყნდა ✓")
        return redirect("shop:upload")
    return render(request, "shop/mobile_upload.html", {"form": form, "editing": None})


@superuser_required
def edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "ცვლილებები შენახულია ✓")
        return redirect("/manage/?tab=models")
    return render(request, "shop/mobile_upload.html", {"form": form, "editing": product})


@superuser_required
@require_POST
def delete(request, pk):
    get_object_or_404(Product, pk=pk).delete()
    messages.success(request, "მოდელი წაიშალა")
    return redirect("/manage/?tab=models")


@superuser_required
@require_POST
def toggle_order(request, pk):
    order = get_object_or_404(Order, pk=pk)
    order.is_completed = not order.is_completed
    order.save(update_fields=["is_completed"])
    return redirect("/manage/?tab=orders")
