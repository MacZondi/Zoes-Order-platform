import streamlit as st
import json
from datetime import datetime
import urllib.parse

# Page configuration
st.set_page_config(
    page_title="Zoe's - Order Now",
    page_icon="🍔",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for food-friendly styling
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
        color: white;
    }
    .stButton>button {
        background: linear-gradient(135deg, #D4AF37 0%, #F4D03F 100%);
        color: black;
        border: none;
        border-radius: 25px;
        padding: 10px 30px;
        font-weight: bold;
2az        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(212, 175, 55, 0.4);
    }
    .menu-card {
        background: #2d2d2d;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 15px rgba(212, 175, 55, 0.2);
        margin-bottom: 20px;
        transition: transform 0.3s;
        border: 1px solid #D4AF37;
    }
    .menu-card:hover {
        transform: translateY(-5px);
        border-color: #F4D03F;
    }
    .cart-item {
        background: #2d2d2d;
        border-left: 4px solid #D4AF37;
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
    }
    h1 {
        color: #D4AF37;
        text-align: center;
        font-size: 3em;
        margin-bottom: 10px;
        font-family: 'Georgia', serif;
    }
    h2, h3 {
        color: #D4AF37;
        font-family: 'Georgia', serif;
    }
    .price-tag {
        color: #D4AF37;
        font-size: 1.5em;
        font-weight: bold;
    }
    .category-title {
        color: #D4AF37;
        font-size: 2em;
        font-family: 'Georgia', serif;
        text-align: center;
        margin: 30px 0 20px 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #D4AF37;
    }
    label {
        color: white !important;
    }
    .stTextInput input, .stTextArea textarea {
        background-color: #2d2d2d;
        color: white;
        border: 1px solid #D4AF37;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'orders' not in st.session_state:
    st.session_state.orders = []
if 'selected_zone' not in st.session_state:
    st.session_state.selected_zone = None

# Delivery zones with fees
DELIVERY_ZONES = {
    "Dagwood": {"fee": 0, "description": "Free delivery"},
    "Soweto": {"fee": 15, "description": "R15 delivery fee"},
    "Johannesburg CBD": {"fee": 25, "description": "R25 delivery fee"},
    "Sandton": {"fee": 30, "description": "R30 delivery fee"},
    "Midrand": {"fee": 35, "description": "R35 delivery fee"},
    "Pretoria": {"fee": 40, "description": "R40 delivery fee"},
}

# Menu items organized by category
MENU_ITEMS = {
    "Dagwood": [
        {"id": "D1", "name": "Dagwood D1", "description": "Chips, Lettuce, Beef patty, Cheese and Avo(Seasonal)", "price": 40.00, "image": ""},
        {"id": "D2", "name": "Dagwood D2", "description": "Chips, Lettuce, Chicken patty, Onion Rings, Cheese", "price": 45.00, "image": ""},
        {"id": "D3", "name": "Dagwood D3", "description": "Chips, Lettuce, Beef patty, Bacon and Avo(Seasonal)", "price": 47.00, "image": ""},
        {"id": "D4", "name": "Dagwood D4", "description": "Chips, Lettuce, Chicken patty, Onion Rings, Cheese, and Bacon", "price": 52.00, "image": ""},
        {"id": "D5", "name": "Dagwood D5", "description": "Chips, Lettuce, Beef patty, Cheese, Bacon, Ham and Avo(Seasonal)", "price": 52.00, "image": ""},
    ],
    "Kota": [
        {"id": "K1", "name": "Kota K1", "description": "Chips, Lettuce, egg and Cheese", "price": 25.00, "image": ""},
        {"id": "K2", "name": "Kota K2", "description": "Chips, Lettuce, French, Special, Vienna and cheese", "price": 30.00, "image": ""},
        {"id": "K3", "name": "Kota K3", "description": "Chips, Lettuce, French, Special, Cheese and Beef patty/Russian", "price": 48.00, "image": ""},
        {"id": "K4", "name": "Kota K4", "description": "Chips, Lettuce, French, Cheese, Chicken patty and Bacon", "price": 46.00, "image": ""},
        {"id": "K5", "name": "Kota K5", "description": "Chips, Lettuce, French, Cheese, Chicken patty, Bacon and Ham", "price": 51.00, "image": ""},
        {"id": "K6", "name": "Kota K6", "description": "Chips, Lettuce, Bacon, Cheese, Ham and Rib Patty", "price": 53.00, "image": ""},
        {"id": "K7", "name": "Kota K7", "description": "Chips, Lettuce, Cheese, Bacon, Ham, Rib patty and Russian", "price": 68.00, "image": ""},
        {"id": "K8", "name": "Kota K8", "description": "Chips, Lettuce, Bacon, Ham, Double Cheese and Prego Steak", "price": 75.00, "image": ""},
        {"id": "K9", "name": "Kota K9", "description": "Chips, Lettuce, Bacon, Double Cheese, Ham, Egg, Rib patty, Beef Patty / Chicken Patty", "price": 79.00, "image": ""},
    ],
    "Plates": [
        {"id": "P1", "name": "Plate P1", "description": "Liver, Pap and Salad", "price": 60.00, "image": ""},
        {"id": "P2", "name": "Plate P2", "description": "Heart, Pap and Salad", "price": 65.00, "image": ""},
        {"id": "P3", "name": "Plate P3", "description": "Heart and Liver mix, Pap and Salad", "price": 60.00, "image": ""},
    ],
    "Sides": [
        {"id": "S1", "name": "Pap", "description": "Traditional pap", "price": 10.00, "image": ""},
        {"id": "S2", "name": "Salad", "description": "Fresh salad", "price": 5.00, "image": ""},
        {"id": "S3", "name": "Rib Patty", "description": "Extra rib patty", "price": 20.00, "image": ""},
        {"id": "S4", "name": "Beef Patty", "description": "Extra beef patty", "price": 18.00, "image": ""},
        {"id": "S5", "name": "Chicken Patty", "description": "Extra chicken patty", "price": 18.00, "image": ""},
        {"id": "S6", "name": "Russian", "description": "Extra russian", "price": 18.00, "image": ""},
        {"id": "S7", "name": "Ham", "description": "Extra ham", "price": 8.00, "image": ""},
        {"id": "S8", "name": "Bacon", "description": "Extra bacon", "price": 8.00, "image": ""},
        {"id": "S9", "name": "Cheese", "description": "Extra cheese", "price": 5.00, "image": ""},
        {"id": "S10", "name": "Egg", "description": "Extra egg", "price": 5.00, "image": ""},
        {"id": "S11", "name": "Onion Rings", "description": "Extra onion rings", "price": 5.00, "image": ""},
    ]
}

# Helper functions
def add_to_cart(item):
    for cart_item in st.session_state.cart:
        if cart_item['id'] == item['id']:
            cart_item['quantity'] += 1
            return
    st.session_state.cart.append({**item, 'quantity': 1})

def remove_from_cart(item_id):
    st.session_state.cart = [item for item in st.session_state.cart if item['id'] != item_id]

def update_quantity(item_id, new_quantity):
    for item in st.session_state.cart:
        if item['id'] == item_id:
            if new_quantity <= 0:
                remove_from_cart(item_id)
            else:
                item['quantity'] = new_quantity
            break

def get_cart_total():
    subtotal = sum(item['price'] * item['quantity'] for item in st.session_state.cart)
    delivery_fee = DELIVERY_ZONES.get(st.session_state.selected_zone, {}).get('fee', 0) if st.session_state.selected_zone else 0
    return subtotal + delivery_fee

def get_cart_subtotal():
    return sum(item['price'] * item['quantity'] for item in st.session_state.cart)

def get_cart_count():
    return sum(item['quantity'] for item in st.session_state.cart)

def create_whatsapp_message(order_details):
    message = f"🍔 *New Order - Zoe's*\n\n"
    message += f"*Customer Details:*\n"
    message += f"Name: {order_details['name']}\n"
    message += f"Phone: {order_details['phone']}\n"
    message += f"Address: {order_details['address']}\n"
    message += f"Delivery Zone: {order_details['zone']}\n\n"
    message += f"*Order Items:*\n"
    
    for item in st.session_state.cart:
        message += f"• {item['name']} x{item['quantity']} - R{item['price'] * item['quantity']:.2f}\n"
    
    message += f"\n*Subtotal: R{get_cart_subtotal():.2f}*\n"
    delivery_fee = DELIVERY_ZONES.get(order_details['zone'], {}).get('fee', 0)
    if delivery_fee > 0:
        message += f"*Delivery Fee: R{delivery_fee:.2f}*\n"
    message += f"*Total: R{get_cart_total():.2f}*\n\n"
    
    if order_details.get('notes'):
        message += f"*Special Instructions:*\n{order_details['notes']}\n\n"
    
    message += f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    
    return urllib.parse.quote(message)

# Header
st.markdown("<h1>ZOE'S</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #D4AF37; font-size: 1.2em;'>Authentic Dagwoods & Kotas</p>", unsafe_allow_html=True)

# Navigation tabs
tab1, tab2, tab3 = st.tabs(["🍽️ Menu", "🛒 Cart", "📋 Checkout"])

# Tab 1: Menu
with tab1:
    # Display each category
    for category, items in MENU_ITEMS.items():
        st.markdown(f"<div class='category-title'>{category}</div>", unsafe_allow_html=True)
        
        cols = st.columns(2)
        for idx, item in enumerate(items):
            with cols[idx % 2]:
                st.markdown(f"""
                <div class="menu-card">
                    <h3 style="color: white;">{item['name']}</h3>
                    <p style="color: #ccc; font-size: 0.9em;">{item['description']}</p>
                    <p class="price-tag">R{item['price']:.2f}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Placeholder for image
                if item['image']:
                    st.image(item['image'], use_container_width=True)
                else:
                    st.markdown("""
                    <div style='background: #1a1a1a; border: 2px dashed #D4AF37; 
                    border-radius: 10px; padding: 60px; text-align: center; color: #666;'>
                        📸 Image Coming Soon
                    </div>
                    """, unsafe_allow_html=True)
                
                if st.button(f"Add to Cart", key=f"add_{item['id']}"):
                    add_to_cart(item)
                    st.success(f"✅ {item['name']} added to cart!")
                    st.rerun()
                
                st.markdown("---")

# Tab 2: Cart
with tab2:
    st.markdown("### Your Cart")
    
    if not st.session_state.cart:
        st.info("🛒 Your cart is empty. Add some delicious items!")
    else:
        for item in st.session_state.cart:
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.markdown(f"**{item['name']}**")
                st.caption(f"R{item['price']:.2f} each")
            
            with col2:
                st.markdown(f"**Qty:** {item['quantity']}")
            
            with col3:
                st.markdown(f"**R{item['price'] * item['quantity']:.2f}**")
            
            with col4:
                if st.button("🗑️", key=f"remove_{item['id']}"):
                    remove_from_cart(item['id'])
                    st.rerun()
            
            # Quantity controls
            col_minus, col_qty, col_plus = st.columns([1, 2, 1])
            with col_minus:
                if st.button("➖", key=f"minus_{item['id']}"):
                    update_quantity(item['id'], item['quantity'] - 1)
                    st.rerun()
            with col_qty:
                st.markdown(f"<center style='color: white;'>{item['quantity']}</center>", unsafe_allow_html=True)
            with col_plus:
                if st.button("➕", key=f"plus_{item['id']}"):
                    update_quantity(item['id'], item['quantity'] + 1)
                    st.rerun()
            
            st.markdown("---")
        
        # Delivery zone selection in cart
        st.markdown("### 🚚 Select Delivery Zone")
        zone_col1, zone_col2 = st.columns([2, 1])
        with zone_col1:
            selected_zone = st.selectbox(
                "Choose your delivery zone",
                options=list(DELIVERY_ZONES.keys()),
                index=list(DELIVERY_ZONES.keys()).index(st.session_state.selected_zone) if st.session_state.selected_zone else 0
            )
            st.session_state.selected_zone = selected_zone
        
        with zone_col2:
            zone_info = DELIVERY_ZONES[selected_zone]
            st.markdown(f"<p style='color: #D4AF37; font-size: 1.1em; margin-top: 30px;'>{zone_info['description']}</p>", unsafe_allow_html=True)
        
        # Cart summary
        delivery_fee = DELIVERY_ZONES[st.session_state.selected_zone]['fee'] if st.session_state.selected_zone else 0
        st.markdown(f"""
        <div style='background: #2d2d2d; padding: 20px; border-radius: 10px; margin-top: 20px; border: 1px solid #D4AF37;'>
            <h3 style="color: #D4AF37;">Order Summary</h3>
            <p style="color: white;"><strong>Items:</strong> {get_cart_count()}</p>
            <p style="color: white;"><strong>Subtotal:</strong> R{get_cart_subtotal():.2f}</p>
            <p style="color: white;"><strong>Delivery Fee:</strong> R{delivery_fee:.2f}</p>
            <p class="price-tag">Total: R{get_cart_total():.2f}</p>
        </div>
        """, unsafe_allow_html=True)

# Tab 3: Checkout
with tab3:
    st.markdown("### Complete Your Order")
    
    if not st.session_state.cart:
        st.warning("⚠️ Your cart is empty. Please add items before checkout.")
    elif not st.session_state.selected_zone:
        st.warning("⚠️ Please select a delivery zone in the Cart tab.")
    else:
        with st.form("checkout_form"):
            st.markdown("#### Delivery Details")
            
            name = st.text_input("Full Name *", placeholder="John Doe")
            phone = st.text_input("Phone Number *", placeholder="0123456789")
            address = st.text_area("Delivery Address *", placeholder="123 Main Street, Township")
            notes = st.text_area("Special Instructions", placeholder="Any special requests?")
            
            # Display selected zone
            st.markdown(f"**Delivery Zone:** {st.session_state.selected_zone} ({DELIVERY_ZONES[st.session_state.selected_zone]['description']})")
            
            submitted = st.form_submit_button("📱 Send Order via WhatsApp", use_container_width=True)
            
            if submitted:
                if not name or not phone or not address:
                    st.error("⚠️ Please fill in all required fields!")
                else:
                    order_details = {
                        'name': name,
                        'phone': phone,
                        'address': address,
                        'zone': st.session_state.selected_zone,
                        'notes': notes,
                        'items': st.session_state.cart.copy(),
                        'subtotal': get_cart_subtotal(),
                        'delivery_fee': DELIVERY_ZONES[st.session_state.selected_zone]['fee'],
                        'total': get_cart_total(),
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    # Save order
                    st.session_state.orders.append(order_details)
                    
                    # Create WhatsApp message
                    whatsapp_message = create_whatsapp_message(order_details)
                    # Replace with your actual WhatsApp number (format: country code + number)
                    whatsapp_url = f"https://wa.me/27123456789?text={whatsapp_message}"
                    
                    st.success("✅ Order prepared! Click the button below to send via WhatsApp:")
                    st.markdown(f"[📱 Open WhatsApp]({whatsapp_url})", unsafe_allow_html=True)
                    
                    # Clear cart
                    st.session_state.cart = []
                    st.session_state.selected_zone = None
                    
                    st.balloons()

# Sidebar: Cart summary
with st.sidebar:
    st.markdown("### 🛒 Quick Cart Summary")
    st.metric("Items", get_cart_count())
    st.metric("Subtotal", f"R{get_cart_subtotal():.2f}")
    
    if st.session_state.selected_zone:
        delivery_fee = DELIVERY_ZONES[st.session_state.selected_zone]['fee']
        st.metric("Delivery", f"R{delivery_fee:.2f}")
        st.metric("Total", f"R{get_cart_total():.2f}")
    
    if st.session_state.cart:
        st.markdown("---")
        for item in st.session_state.cart:
            st.caption(f"{item['name']} x{item['quantity']}")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #D4AF37; padding: 20px;'>
    <p style='font-family: Georgia, serif; font-size: 1.2em;'>🍔 ZOE'S - Dagwood Specialist</p>
    <p>📞 Call us: 012 345 6789 | 📧 Email: orders@zoes.co.za</p>
    <p style='font-size: 0.9em; color: #999;'>Based in Dagwood, Soweto</p>
</div>
""", unsafe_allow_html=True)