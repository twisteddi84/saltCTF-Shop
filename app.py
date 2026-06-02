from flask import Flask
import os
from extensions import db, login_manager



def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'ctf-shop-secret-2024')
    db_path = os.path.join(app.instance_path, 'shop.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor faz login para aceder a esta página.'

    with app.app_context():
        from models import User, Product, Review, CartItem, Order, OrderItem, Coupon, UserCoupon

        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))

        from routes.auth import auth_bp
        from routes.shop import shop_bp
        from routes.cart import cart_bp
        from routes.admin import admin_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(shop_bp)
        app.register_blueprint(cart_bp)
        app.register_blueprint(admin_bp)

        # Serve robots.txt
        @app.route('/robots.txt')
        def robots():
            from flask import send_file
            return send_file(os.path.join(os.path.dirname(__file__), 'robots.txt'), mimetype='text/plain')

        # Dummy JWT token endpoint (red herring for CTF)
        @app.route('/api/token')
        def get_dummy_token():
            from flask import jsonify
            # Este token é FAKE e não é utilizado no site
            jwt = 'eyJhbGciOiJub25lIn0.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiYWRtaW4iOnRydWUsImlhdCI6MTc3ODQzMzI4OX0.'
            return jsonify({
                'token': jwt,
                'type': 'Bearer',
                'expires_in': 3600
            })

        # Download auth tokens file
        @app.route('/auth-tokens')
        def download_auth_tokens():
            from flask import send_file
            auth_tokens_path = os.path.join(os.path.dirname(__file__), '.auth-tokens')
            if os.path.exists(auth_tokens_path):
                return send_file(auth_tokens_path, as_attachment=True, download_name='auth-tokens.txt', mimetype='text/plain')
            return "Ficheiro não encontrado", 404

        db.create_all()
        seed_data()

    return app


def seed_data():
    from models import User, Product, Review, Coupon
    from werkzeug.security import generate_password_hash

    if User.query.count() == 0:
        # ⚠️ IMPORTANTE: Admin foi REMOVIDO por segurança
        # Nenhum admin será criado automaticamente para evitar ataques
        users = [
            User(username='alice', email='alice@example.com',
                 password=generate_password_hash('alice123'), balance=30.0),
            User(username='bob', email='bob@example.com',
                 password=generate_password_hash('bob123'), balance=30.0),
        ]
        db.session.add_all(users)
        db.session.commit()

    if Product.query.count() == 0:
        products = [
            Product(name='USB Rubber Ducky', description='Dispositivo HID que simula um teclado para automatizar ataques físicos. Perfeito para pentesters.', price=89.99, stock=15, category='Hardware', image='rubber_ducky.png'),
            Product(name='Flipper Zero', description='Ferramenta multi-protocolo portátil para RF, NFC, infravermelhos e muito mais. O canivete suíço do hacker.', price=169.99, stock=8, category='Hardware', image='flipper.png'),
            Product(name='Kali Linux USB 64GB', description='USB bootável com Kali Linux completo, todas as ferramentas pré-instaladas e persistência configurada.', price=69.99, stock=30, category='Software', image='kali_usb.png'),
            Product(name='HackRF One', description='Rádio definido por software (SDR) capaz de transmitir e receber de 1 MHz a 6 GHz. Essencial para RF hacking.', price=299.99, stock=5, category='Hardware', image='hackrf.png'),
            Product(name='Curso Web Hacking Pro', description='Acesso vitalício ao curso completo de web hacking: SQLi, XSS, SSRF, XXE, RCE e muito mais. 120+ horas.', price=89.99, stock=999, category='Cursos', image='course_web.png'),
            Product(name='Lock Pick Set Professional', description='Kit profissional de lock picking com 32 ferramentas. Inclui guia de treino e locks transparentes.', price=99.99, stock=20, category='Físico', image='lockpick.png'),
            Product(name='WiFi Pineapple', description='Plataforma de auditoria wireless avançada. Realiza ataques MITM, captive portals e muito mais.', price=119.99, stock=10, category='Hardware', image='pineapple.png'),
            Product(name='CTF Hoodie Edição Limitada', description='Hoodie premium com design exclusivo "I void warranties". Material anti-estático, bolso para laptop.', price=54.99, stock=50, category='Merch', image='hoodie.png'),
        ]
        db.session.add_all(products)
        db.session.commit()

    if Review.query.count() == 0:
        reviews = [
            Review(author='n0p_sled', avatar='👾', rating=5, product_name='USB Rubber Ducky',
                   text='Absolutamente fantástico. Automatizei todo o meu lab de pentest em menos de 1 hora. Chegou rápido e bem embalado.'),
            Review(author='r00tkit', avatar='🐱', rating=5, product_name='Flipper Zero',
                   text='Melhor compra do ano. Já clonou NFC, abriu portões RF e até emulei um cartão do trabalho. Suporte da loja excelente!'),
            Review(author='0xDEADBEEF', avatar='💀', rating=4, product_name='HackRF One',
                   text='Hardware incrível para SDR. Aprendi mais em 2 semanas do que em meses de estudo teórico. Recomendo o curso junto.'),
            Review(author='h4x0r_gurl', avatar='🦊', rating=5, product_name='Curso Web Hacking Pro',
                   text='O curso é absolutamente completo. Passei de iniciante a resolver CTFs de web em 3 meses. Vale cada cêntimo!'),
            Review(author='p4ck3t_sniff3r', avatar='🦈', rating=5, product_name='WiFi Pineapple',
                   text='Ferramenta profissional a um preço justo. Uso em auditorias reais com clientes. A loja foi rápida na entrega.'),
            Review(author='bytebandit', avatar='🤖', rating=4, product_name='Lock Pick Set Professional',
                   text='Kit de qualidade excepcional. As tensioners são ótimas e as picks aguentam bem o uso intenso. Bom para treino diário.'),
            Review(author='null_ptr', avatar='👽', rating=5, product_name='Kali Linux USB 64GB',
                   text='Configuração perfeita, arrancou logo no primeiro boot. Tem tudo o que preciso para CTFs e pentest. Super recomendado!'),
        ]
        db.session.add_all(reviews)
        db.session.commit()

    if Coupon.query.count() == 0:
        coupons = [
            Coupon(code='HACKER10-SALTCTF-EDITION2026', discount=10.0, max_uses=999, is_active=True),
        ]
        db.session.add_all(coupons)
        db.session.commit()


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
