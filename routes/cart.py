from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import login_required, current_user
from app import db
from models import Product, CartItem, Order, OrderItem, UserCoupon, Coupon
from time import sleep

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/cart')
@login_required
def view_cart():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    subtotal = sum(item.product.price * item.quantity for item in items)

    discount = 0
    applied_coupons = UserCoupon.query.filter_by(user_id=current_user.id).all()

    for uc in applied_coupons:
        if uc.coupon.is_active:
            discount += uc.coupon.discount

    total = max(subtotal - discount, 0)
    cart_count = sum(item.quantity for item in items)

    return render_template(
        'cart.html',
        items=items,
        total=total,
        subtotal=subtotal,
        discount=discount,
        cart_count=cart_count
    )


@cart_bp.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    qty = int(request.form.get('quantity', 1))

    if qty < 1:
        qty = 1

    existing = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()

    if existing:
        new_qty = existing.quantity + qty
        if new_qty > product.stock:
            flash(f'Stock insuficiente. Máximo disponível: {product.stock}', 'error')
            return redirect(url_for('shop.product_detail', product_id=product_id))
        existing.quantity = new_qty
    else:
        if qty > product.stock:
            flash(f'Stock insuficiente. Máximo disponível: {product.stock}', 'error')
            return redirect(url_for('shop.product_detail', product_id=product_id))
        cart_item = CartItem(user_id=current_user.id, product_id=product_id, quantity=qty)
        db.session.add(cart_item)

    db.session.commit()
    flash(f'"{product.name}" adicionado ao carrinho!', 'success')
    return redirect(url_for('shop.product_detail', product_id=product_id))


@cart_bp.route('/cart/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/cart/update/<int:item_id>', methods=['POST'])
@login_required
def update_cart(item_id):
    item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first_or_404()
    qty = int(request.form.get('quantity', 1))

    if qty < 1:
        db.session.delete(item)
    elif qty > item.product.stock:
        flash('Stock insuficiente.', 'error')
        return redirect(url_for('cart.view_cart'))
    else:
        item.quantity = qty

    db.session.commit()
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/checkout', methods=['POST'])
@login_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.id).all()

    if not items:
        flash('O teu carrinho está vazio.', 'error')
        return redirect(url_for('cart.view_cart'))

    subtotal = sum(item.product.price * item.quantity for item in items)

    discount = 0
    applied_coupons = UserCoupon.query.filter_by(user_id=current_user.id).all()

    for uc in applied_coupons:
        if uc.coupon.is_active:
            discount += uc.coupon.discount

    total = max(subtotal - discount, 0)
    if current_user.balance < total:
        flash(f'Saldo insuficiente. Precisas de €{total:.2f} mas tens €{current_user.balance:.2f}.', 'error')
        return redirect(url_for('cart.view_cart'))

    for item in items:
        if item.quantity > item.product.stock:
            flash(f'Stock insuficiente para "{item.product.name}".', 'error')
            return redirect(url_for('cart.view_cart'))

    order = Order(user_id=current_user.id, total=total)
    db.session.add(order)
    db.session.flush()

    for item in items:
        order_item = OrderItem(
            order_id=order.id,
            product_name=item.product.name,
            product_price=item.product.price,
            quantity=item.quantity
        )
        item.product.stock -= item.quantity
        db.session.add(order_item)
        db.session.delete(item)

    current_user.balance -= total

    # 🔥 remover cupons do banco de dados após compra
    UserCoupon.query.filter_by(user_id=current_user.id).delete()

    # 🚩 Flag estática para todas as ordens
    flag = 'saltCTF{Its_a_R4c3_cond1t1ion_:)_}'
    order.flag = flag

    db.session.commit()

    flash(f'✅ Compra realizada com sucesso! Gastaste €{total:.2f}. Saldo restante: €{current_user.balance:.2f}. Número da ordem: {flag}', 'success')
    return redirect(url_for('shop.profile'))


@cart_bp.route('/apply-coupon', methods=['POST'])
@login_required
def apply_coupon():
    code = request.form.get('coupon', '').strip().upper()

    # Verificar se o utilizador já aplicou um cupom
    existing_coupon = UserCoupon.query.filter_by(user_id=current_user.id).first()
    if existing_coupon:
        flash('Cupão já aplicado.', 'error')
        return redirect(url_for('cart.view_cart'))

    # Buscar o cupom no banco de dados
    coupon = Coupon.query.filter_by(code=code).first()

    if not coupon:
        flash('Código inválido', 'error')
        return redirect(url_for('cart.view_cart'))

    if not coupon.is_active:
        flash('Cupão não está ativo.', 'error')
        return redirect(url_for('cart.view_cart'))

    if coupon.current_uses >= coupon.max_uses:
        flash('Cupão expirou (limite de usos atingido).', 'error')
        return redirect(url_for('cart.view_cart'))

    # Aplicar cupom ao utilizador
    user_coupon = UserCoupon(user_id=current_user.id, coupon_id=coupon.id)
    coupon.current_uses += 1
    db.session.add(user_coupon)
    db.session.commit()

    flash(f'✅ Cupão aplicado! Desconto: €{coupon.discount:.2f}', 'success')
    print(f'Cupão aplicado ao utilizador {current_user.id}: {code}', 'info')
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/remove-coupon', methods=['POST'])
@login_required
def remove_coupon():
    user_coupon = UserCoupon.query.filter_by(user_id=current_user.id).first()
    if user_coupon:
        # Decrementar o contador de usos
        user_coupon.coupon.current_uses -= 1
        db.session.delete(user_coupon)
        db.session.commit()
        flash('Cupão removido', 'info')
    else:
        flash('Nenhum cupão para remover', 'error')
    return redirect(url_for('cart.view_cart'))
