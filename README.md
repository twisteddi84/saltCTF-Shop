# 🚩 CTF Shop

Uma loja completa de ferramentas CTF construída com Flask, pronta para correr em Docker.

> **Desafio de segurança:** Exploração de race condition no módulo de checkout para contornar limitações de stock e saldo.

---

## 📝 Sobre

**CTF Shop** é uma aplicação web educacional desenvolvida para demonstrar vulnerabilidades de segurança em sistemas de e-commerce, especialmente **race conditions** em operações críticas. O projeto é totalmente funcional com autenticação, carrinho de compras, e sistema de pagamento — mas contém uma vulnerabilidade intencional que permite aos atacantes explorar timing attacks no checkout.

## 🚀 Como executar

### Com Docker Compose (recomendado)
```bash
docker-compose up --build
```

### Com Docker
```bash
docker build -t ctf-shop .
docker run -p 5000:5000 ctf-shop
```

Acede em: **http://localhost:5000**


## 🛍️ Funcionalidades

- **Autenticação** — Login, registo e logout
- **Loja** — 8 produtos em categorias: Hardware, Software, Cursos, Físico, Merch
- **Filtro por categoria** — Filtragem dinâmica no frontend
- **Página de produto** — Detalhe completo com stock e saldo em tempo real
- **Carrinho** — Adicionar, actualizar quantidade, remover itens
- **Checkout** — Deduz do saldo do utilizador, verifica stock
- **Perfil** — Saldo, histórico de encomendas completo
- **Reviews** — Carrossel infinito com reviews de utilizadores falsos

---

## 🎯 Desafio CTF: Race Condition no Checkout

Este é um **CTF de vulnerabilidade em aplicações web** focado em explorar uma **race condition** no módulo de checkout.

### 🚨 A Vulnerabilidade

O sistema de checkout tem uma janela de timing onde é possível explorar uma race condition entre:
1. **Verificação de stock** — O servidor verifica se há stock disponível
2. **Dedução do saldo** — O servidor deduz o valor da compra do utilizador
3. **Atualização do stock** — O servidor reduz o stock do produto

Se dois utilizadores (ou requisições paralelas) tentarem comprar o mesmo produto *quase ao mesmo tempo*, é possível:
- **Ambos passarem a verificação de stock** (antes de qualquer um ter reduzido o stock)
- **O stock ficar negativo** — permitindo "vender" mais produtos do que existem
- **Obter produtos grátis** — ao explorar o timing entre a verificação de preço e a dedução do saldo

### 🎓 Como explorar

1. Faça login com uma conta (ex: `alice` / `alice123`)
2. Seleccione um produto com stock limitado
3. Envie **múltiplas requisições de checkout em paralelo** (usando ferramentas como `curl`, `Burp Suite` ou um script Python)
4. Se explorado corretamente, conseguirá comprar mais unidades do que o stock disponível, ou até contornar o saldo requerido

### 🛠️ Ferramentas sugeridas para o ataque

```bash
# Usando curl em paralelo
for i in {1..5}; do
  curl -X POST http://localhost:5000/checkout \
    -H "Content-Type: application/json" \
    -d '{"product_id": 1}' &
done
wait
```

---

## 🗂️ Estrutura do Projeto

```
ctf-shop/
├── app.py              # App factory + seed data
├── models.py           # Modelos SQLAlchemy
├── routes/
│   ├── auth.py         # Login, registo, logout
│   ├── shop.py         # Índice, detalhe de produto, perfil
│   └── cart.py         # Carrinho e checkout
├── templates/
│   ├── base.html       # Layout base
│   ├── index.html      # Página principal
│   ├── product.html    # Detalhe de produto
│   ├── cart.html       # Carrinho
│   ├── profile.html    # Perfil do utilizador
│   ├── login.html      # Login
│   └── register.html   # Registo
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## 🔧 Desenvolvimento local

```bash
pip install -r requirements.txt
python app.py
```
