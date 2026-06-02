from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models import User, Order, Product

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to check if user is admin - SECURITY: Todos os acessos são bloqueados"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # SEGURANÇA: Admin access está completamente desabilitado
        # Nenhum utilizador pode aceder, mesmo que is_admin=True
        flash('Acesso negado.', 'error')
        return redirect(url_for('shop.index'))
    return decorated_function

@admin_bp.route('/')
def admin_index():
    """Redirect to error"""
    flash('Acesso negado.', 'error')
    return redirect(url_for('shop.index'))

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard - DUMMY/FAKE for distraction"""
    total_users = User.query.count()
    total_orders = Order.query.count()
    total_revenue = sum(order.total for order in Order.query.all()) or 0
    total_products = Product.query.count()
    
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    top_users = User.query.order_by(User.balance.desc()).limit(5).all()
    
    return render_template(
        'admin.html',
        total_users=total_users,
        total_orders=total_orders,
        total_revenue=total_revenue,
        total_products=total_products,
        recent_orders=recent_orders,
        top_users=top_users
    )

@admin_bp.route('/settings')
@login_required
@admin_required
def settings():
    """Admin settings - DUMMY route"""
    flash('Funcionalidade de settings ainda em desenvolvimento', 'info')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/users')
@login_required
@admin_required
def manage_users():
    """Manage users - DUMMY route"""
    flash('Funcionalidade de gestão de utilizadores ainda em desenvolvimento', 'info')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/products')
@login_required
@admin_required
def manage_products():
    """Manage products - DUMMY route"""
    flash('Funcionalidade de gestão de produtos ainda em desenvolvimento', 'info')
    return redirect(url_for('admin.dashboard'))
