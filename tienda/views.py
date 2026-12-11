from django.shortcuts import render
from django.shortcuts import get_object_or_404
from .models import Product, Category
from carrito.forms import CartAddProductForm

def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True).select_related('category') 
    
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
        
    context = {'category': category, 'categories': categories, 'products': products}
    return render(request, 'tienda/product_list.html', context)

def product_detail(request, id, slug):
    product = get_object_or_404(Product.objects.select_related('category'), id=id, slug=slug, available=True)
    form = CartAddProductForm()
    return render(request, "tienda/product_detail.html", {"product": product, "form": form})

