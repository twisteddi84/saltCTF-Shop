from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import Product, Review, CartItem

shop_bp = Blueprint('shop', __name__)

@shop_bp.route('/')
def index():
    products = Product.query.all()
    reviews = Review.query.all()
    cart_count = 0
    if current_user.is_authenticated:
        cart_count = sum(item.quantity for item in current_user.cart_items)
    return render_template('index.html', products=products, reviews=reviews, cart_count=cart_count)

@shop_bp.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    cart_count = 0
    if current_user.is_authenticated:
        cart_count = sum(item.quantity for item in current_user.cart_items)
    return render_template('product.html', product=product, cart_count=cart_count)

@shop_bp.route('/profile')
@login_required
def profile():
    from models import Order
    cart_count = sum(item.quantity for item in current_user.cart_items)
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('profile.html', cart_count=cart_count, orders=orders)
