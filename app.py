import datetime
import io
from urllib.parse import quote
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Restaurant POS", page_icon="🍽️", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(180deg,#f7f3ea,#fffdf8);color:#17352b}
.block-container{max-width:1180px;padding-top:1.1rem}
.hero{background:linear-gradient(135deg,#123c2e,#1d6a4a 60%,#c9a24b);color:white;border-radius:24px;padding:24px;box-shadow:0 14px 34px rgba(18,60,46,.25);margin-bottom:16px}
.hero h1{color:white;margin:4px 0}.hero p{margin:0;opacity:.95}
[data-testid="stMetric"]{background:white;border:1px solid #e4dcc8;border-top:4px solid #c9a24b;border-radius:16px;padding:14px}
.stButton>button,.stDownloadButton>button{background:linear-gradient(180deg,#fff7f7,#f2b6b6);color:#333;border:1px solid #d8c99a;box-shadow:0 2px 8px rgba(18,60,46,.08);border-radius:14px;font-weight:800;padding:.45rem .35rem;min-height:42px;font-size:13px;line-height:1.25;white-space:normal}
.stButton>button:hover,.stDownloadButton>button:hover{background:#14532d;color:white}
[data-testid="stExpander"]{background:white;border:1px solid #e4dcc8;border-radius:16px}
.stTabs [data-baseweb="tab-list"]{gap:8px;flex-wrap:wrap}
.stTabs [data-baseweb="tab"]{background:white;border:1px solid #d8c99a;border-radius:999px;padding:10px 16px;font-weight:800}
.stTabs [aria-selected="true"]{background:#14532d!important;color:white!important}
.stTextInput input,.stNumberInput input,.stTextArea textarea{border-radius:12px!important;border:1px solid #cbbd8d!important}
div[data-testid="stDataFrame"]{background:white;border-radius:16px;padding:6px}
@media(max-width:700px){.hero{padding:14px}.hero h1{font-size:24px}.block-container{padding-left:.55rem;padding-right:.55rem}[data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:wrap!important;gap:.45rem!important}[data-testid="stColumn"]{flex:0 0 31%!important;min-width:31%!important;width:31%!important}}
</style>
<div class="hero"><small>ENTRECÔTE CAFÉ DE PARIS · MSHEIREB</small><h1>🍽️ Best Restaurant POS</h1>
<p>Order · Kitchen · Bill · Payment · Inventory · Supplier · LPO — सबै एउटै ठाउँमा, सजिलो चलाउने।</p></div>
""", unsafe_allow_html=True)

DEFAULT_MENU = [
    ["FOOD MENU", "Beef Australian Angus", 299, True],
    ["FOOD MENU", "Beef New Zealand", 195, True],
    ["FOOD MENU", "Beef Wagyu 7+", 485, True],
    ["FOOD MENU", "Beef Wagyu 9+", 595, True],
    ["FOOD MENU", "Butter Sauce", 35, True],
    ["FOOD MENU", "Portion Butter Sauce", 0, True],
    ["FOOD MENU", "Portion French Fries", 0, True],
    ["FOOD MENU", "Portion Green Salad", 0, True],
    ["FOOD MENU", "Salad & Fries", 65, True],
    ["FOOD MENU", "Used Cooking Oil", 0, True],
    ["DRINKS", "Evian Large", 32, True], ["BEVERAGES", "Evian Small", 15, True], ["BEVERAGES", "Evian Sparkling Small", 18, True], ["BEVERAGES", "Evian Sparkling Large", 30, True], ["BEVERAGES", "Pina Colada", 29, True], ["BEVERAGES", "Espresso Single", 19, True], ["BEVERAGES", "Espresso Double", 23, True], ["BEVERAGES", "Cappuccino / Latte", 28, True], ["BEVERAGES", "Hot Chocolate", 30, True], ["BEVERAGES", "Tea Forte Premium", 30, True],
    ["ZERO ITEMS", "A Pick Up", 0, True],
    ["ZERO ITEMS", "Brown Bread", 0, True],
    ["DESSERTS", "Cheesecake", 42, True],
    ["FOOD MENU", "Entrecote Steak", 0, True], ["FOOD MENU", "Entrecote Ribeye Steak", 0, True],
    ["FOOD MENU", "Entrecote Fillet Steak", 0, True], ["FOOD MENU", "Entrecote Lamb Steak", 0, True],
    ["FOOD MENU", "Entrecote Chicken Steak", 0, True], ["FOOD MENU", "Entrecote Salmon Steak", 0, True],
    ["FOOD MENU", "Entrecote Beef Burger", 0, True], ["FOOD MENU", "Entrecote Chicken Burger", 0, True],
    ["FOOD MENU", "Steak Sandwich", 0, True], ["FOOD MENU", "Chicken Sandwich", 0, True],
    ["FOOD MENU", "Caesar Salad", 0, True], ["FOOD MENU", "Garden Salad", 0, True],
    ["FOOD MENU", "Lentil Soup", 0, True], ["FOOD MENU", "Mushroom Soup", 0, True],
    ["FOOD MENU", "Chicken Cream Soup", 0, True], ["FOOD MENU", "Burrata", 0, True],
    ["FOOD MENU", "Cheese Selection", 0, True], ["FOOD MENU", "Cheese Platter", 0, True],
    ["DESSERTS", "Profiteroles", 42, True], ["DESSERTS", "Fondant", 46, True],
    ["DESSERTS", "Pain Perdu", 0, True], ["DESSERTS", "Ice Cream (1 Scoop)", 29, True],
    ["DESSERTS", "Ice Cream (2 Scoops)", 0, True], ["DESSERTS", "Millefeuille", 0, True],
    ["DESSERTS", "Fresh Fruit", 0, True], ["DESSERTS", "Fruit Salad", 0, True],
    ["DESSERTS", "Gateau", 0, True], ["DESSERTS", "Caramelized Pineapple", 0, True],
    ["DESSERTS", "Creme Brulee", 38, True], ["DESSERTS", "Entrecote Tiramisu", 38, True],
    ["DESSERTS", "Lava Cake", 0, True], ["DESSERTS", "Apple Pie", 0, True],
    ["DESSERTS", "Blueberry Pie", 0, True], ["DESSERTS", "Eclair", 0, True],
    ["BEVERAGES", "Mocktail", 0, True], ["BEVERAGES", "Soft Drink", 18, True],
    ["BEVERAGES", "Fresh Juice", 28, True], ["BEVERAGES", "Milkshake", 35, True],
    ["BEVERAGES", "Mojito", 29, True], ["BEVERAGES", "Cold Coffee", 0, True],
    ["BEVERAGES", "Tea", 30, True], ["BEVERAGES", "Coffee", 28, True],
    ["BEVERAGES", "Smoothie", 0, True], ["BEVERAGES", "Iced Tea", 29, True],
    ["BEVERAGES", "Lemonade", 0, True], ["BEVERAGES", "Cocktail", 32, True],
    ["ZERO ITEMS", "BUTTER (ZERO)", 0, True], ["ZERO ITEMS", "RANCH SAUCE (ZERO)", 0, True],
    ["ZERO ITEMS", "MAYO (ZERO)", 0, True], ["ZERO ITEMS", "KETCHUP (ZERO)", 0, True],
    ["ZERO ITEMS", "MUSTARD (ZERO)", 0, True], ["ZERO ITEMS", "STEAK SAUCE (ZERO)", 0, True],
    ["ZERO ITEMS", "EXTRA FRIES", 0, True], ["ZERO ITEMS", "SALAD (ZERO)", 0, True],
    ["ZERO ITEMS", "SALAD WITH WALNUTS (ZERO)", 0, True],
]
SECTIONS = {
    "Section 1": [str(i) for i in range(1, 19)],
    "Section 2": [str(i) for i in range(19, 37)],
    "Terrace": [f"T{i}" for i in range(1, 13)],
}
TABLES = [f"{section} · Table {table}" for section, tables in SECTIONS.items() for table in tables] + ["Takeaway", "Delivery"]

if "menu" not in st.session_state:
    st.session_state.menu = pd.DataFrame(DEFAULT_MENU, columns=["Category", "Item", "Price", "Available"])
if "carts" not in st.session_state:
    st.session_state.carts = {table: {} for table in TABLES}
if "orders" not in st.session_state:
    st.session_state.orders = []
if "sales" not in st.session_state:
    st.session_state.sales = []
if "next_order" not in st.session_state:
    st.session_state.next_order = 101
if "reserved_tables" not in st.session_state:
    st.session_state.reserved_tables = set()
if "reservations" not in st.session_state:
    st.session_state.reservations = []
if "waitlist" not in st.session_state:
    st.session_state.waitlist = []
if "printed_tables" not in st.session_state:
    st.session_state.printed_tables = set()
if "updated_tables" not in st.session_state:
    st.session_state.updated_tables = set()
if "selected_table" not in st.session_state:
    st.session_state.selected_table = TABLES[0]

def cart_rows(table):
    rows = []
    for item, data in st.session_state.carts[table].items():
        rows.append({"Item": item, "Qty": data["qty"], "Price": data["price"],
                     "Total": data["qty"] * data["price"]})
    return pd.DataFrame(rows, columns=["Item", "Qty", "Price", "Total"])

def add_item(table, item, price):
    cart = st.session_state.carts[table]
    if item not in cart:
        cart[item] = {"qty": 0, "price": float(price), "note": ""}
    cart[item]["qty"] += 1
    cart[item]["price"] = float(price)

def add_quick_note(table, item, chip):
    cart = st.session_state.carts[table]
    if item in cart:
        old = cart[item].get("note", "")
        cart[item]["note"] = chip if not old else (old if chip in old else f"{old}, {chip}")
        st.session_state[f"item_note_input_{table}_{item}"] = cart[item]["note"]

def change_qty(table, item, change):
    cart = st.session_state.carts[table]
    if item in cart:
        cart[item]["qty"] += change
        if cart[item]["qty"] <= 0:
            del cart[item]

USERS = {
    "Service": {"pin": "1111", "role": "Service"},
    "Cashier": {"pin": "2222", "role": "Cashier"},
    "Kitchen": {"pin": "3333", "role": "Kitchen"},
    "Manager": {"pin": "9999", "role": "Manager"},
}
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "inventory" not in st.session_state:
    st.session_state.inventory = pd.DataFrame([
        ["Beef Australian Angus", 20, "kg", 5, 0, ""],
        ["French Fries", 30, "kg", 10, 0, ""],
        ["Green Salad", 15, "kg", 5, 0, ""],
        ["Evian Large", 48, "bottle", 12, 0, ""],
        ["Butter Sauce", 20, "portion", 5, 0, ""],
    ], columns=["Item", "Stock", "Unit", "Reorder Level", "Cost QAR", "Supplier"])
if "suppliers" not in st.session_state:
    st.session_state.suppliers = pd.DataFrame(columns=["Supplier", "Contact Person", "Email", "Phone / Number", "Address / Place"])
if "purchases" not in st.session_state:
    st.session_state.purchases = []
if "lpo_counter" not in st.session_state:
    st.session_state.lpo_counter = 1001
if "customers" not in st.session_state:
    st.session_state.customers = pd.DataFrame(columns=["Name", "Mobile / Telephone", "Address / Place", "Note"])
if "login_history" not in st.session_state:
    st.session_state.login_history = []
if not st.session_state.current_user:
    st.subheader("🔐 Staff Login")
    st.caption("Sapaad style: staff छान्नुहोस्, आफ्नो PIN हाल्नुहोस्। Demo PIN: Service 1111, Cashier 2222, Kitchen 3333, Manager 9999 — पछि change गर्नुपर्छ।")
    login_user = st.selectbox("Staff / Username", list(USERS))
    login_pin = st.text_input("PIN / Password", type="password")
    if st.button("Login", type="primary"):
        if login_pin == USERS[login_user]["pin"]:
            st.session_state.current_user = login_user
            st.session_state.login_history.append({"Time": datetime.datetime.now().strftime("%H:%M"), "Staff": login_user, "Role": USERS[login_user]["role"]})
            st.rerun()
        else:
            st.error("PIN मिलेन।")
    st.stop()
current_user = st.session_state.current_user
current_role = USERS[current_user]["role"]
top_a, top_b = st.columns([4, 1])
top_a.write(f"### Hi, {current_user}! · {current_role}")
if top_b.button("Logout"):
    st.session_state.current_user = None
    st.rerun()
dash1, dash2, dash3, dash4 = st.columns(4)
dash1.metric("🟠 Running Orders", sum(1 for cart in st.session_state.carts.values() if cart))
dash2.metric("✅ Completed Bills", len(st.session_state.sales))
dash3.metric("💰 आजको बिक्री", f"QAR {sum(sale.get('Total', 0) for sale in st.session_state.sales):.2f}")
dash4.metric("⚠️ Low Stock", int((st.session_state.inventory["Stock"] <= st.session_state.inventory["Reorder Level"]).sum()))
st.caption("काम गर्ने क्रम: 1️⃣ Table छान्नुहोस्  2️⃣ Item थिच्नुहोस्  3️⃣ Kitchen मा पठाउनुहोस्  4️⃣ Bill / Payment  5️⃣ Report हेर्नुहोस्")

order_tab, kitchen_tab, bill_tab, report_tab, inventory_tab, supplier_tab, purchase_tab, call_tab, menu_tab = st.tabs(
    ["🧾 Order", "👨‍🍳 Kitchen", "💳 Bill / Payment", "📊 Daily Report", "📦 Inventory", "🏢 Supplier", "🧾 Purchase / LPO", "📞 Call Center / CRM", "🍽️ Menu Setup"])

with order_tab:
    if current_role not in ("Service", "Manager"): st.warning("यो role लाई Order permission छैन।")
    top1, top2 = st.columns([1, 3])
    if top1.button("🔄 Reload"):
        st.rerun()
    top2.subheader("Entrecôte Café de Paris - Msheireb · Dine-In")
    with st.sidebar.expander("🌐 Online Reservation — Table Reserve गर्नुहोस्", expanded=True):
        res_name = st.text_input("👤 Guest को नाम", key="res_name")
        res_phone = st.text_input("📱 Mobile number", key="res_phone")
        res_table = st.selectbox("🪑 Table छान्नुहोस्", TABLES[:-2], key="res_table")
        res_date = st.date_input("📅 मिति", key="res_date")
        res_time = st.time_input("🕐 समय", key="res_time")
        res_guests = st.number_input("👥 कति जना?", 1, 30, value=2, key="res_guests")
        res_note = st.text_input("📝 Note (Birthday, window seat...)", key="res_note")
        if st.button("✅ Reservation Confirm गर्नुहोस्", type="primary", use_container_width=True):
            if res_table in st.session_state.reserved_tables:
                st.error("यो table पहिल्यै reserved छ, अर्को table छान्नुहोस्।")
            elif res_name.strip() and res_phone.strip():
                st.session_state.reserved_tables.add(res_table)
                st.session_state.reservations.append({"Guest": res_name, "Phone": res_phone, "Table": res_table, "Date": str(res_date), "Time": str(res_time), "Guests": int(res_guests), "Note": res_note})
                st.success(f"✅ {res_table} reserved भयो — {res_name}, {res_date} {res_time}, {res_guests} जना")
            else:
                st.error("नाम र mobile number हाल्नुहोस्।")
        if st.session_state.reservations:
            res_search = st.text_input("🔎 Reservation खोज्नुहोस् (नाम / mobile)", key="res_search")
            if res_search:
                st.dataframe(pd.DataFrame([r for r in st.session_state.reservations if res_search.lower() in str(r).lower()]), hide_index=True, use_container_width=True)
            st.write(f"**आजका Reservation: {len(st.session_state.reservations)} वटा · जम्मा Guest: {sum(r['Guests'] for r in st.session_state.reservations)} जना**")
            st.dataframe(pd.DataFrame(sorted(st.session_state.reservations, key=lambda r: (r["Date"], r["Time"]))), hide_index=True, use_container_width=True)
            last_res = st.session_state.reservations[-1]
            st.markdown(f"[💬 Guest लाई WhatsApp मा confirm पठाउनुहोस्](https://wa.me/{''.join(ch for ch in last_res['Phone'] if ch.isdigit())}?text=Namaste%20{last_res['Guest']}%2C%20tapaaiko%20table%20reserved%20bhayo)")
            st.download_button("📥 Reservation list download", pd.DataFrame(st.session_state.reservations).to_csv(index=False), file_name="reservations.csv")
            cancel_table = st.selectbox("❌ कुन reservation cancel गर्ने?", [r["Table"] for r in st.session_state.reservations], key="cancel_res")
            if st.button("✅ Guest आयो — Table खोल्नुहोस्"):
                st.session_state.reserved_tables.discard(cancel_table)
                st.session_state.selected_table = cancel_table
                st.session_state.show_menu = True
                st.rerun()
            if st.button("🚫 Guest आएन (No Show)"):
                st.session_state.reservations = [r for r in st.session_state.reservations if r["Table"] != cancel_table]
                st.session_state.reserved_tables.discard(cancel_table)
                st.warning(f"{cancel_table} No Show — table खाली भयो।")
                st.rerun()
            if st.button("Reservation Cancel गर्नुहोस्"):
                st.session_state.reservations = [r for r in st.session_state.reservations if r["Table"] != cancel_table]
                st.session_state.reserved_tables.discard(cancel_table)
                st.success(f"{cancel_table} reservation cancel भयो।")
                st.rerun()
    with st.expander("⏳ Waitlist — Table नभए पालो"):
        wait_name = st.text_input("👤 Waitlist नाम", key="wait_name")
        wait_phone = st.text_input("📱 Waitlist mobile", key="wait_phone")
        wait_guests = st.number_input("👥 Waitlist कति जना?", 1, 30, value=2, key="wait_guests")
        if st.button("Waitlist मा राख्नुहोस्"):
            if wait_name.strip():
                st.session_state.waitlist.append({"Guest": wait_name, "Phone": wait_phone, "Guests": int(wait_guests)})
                st.success(f"{wait_name} waitlist मा पर्यो, पालो {len(st.session_state.waitlist)}")
        if st.session_state.waitlist:
            st.write(f"⏳ अनुमानित पर्खाइ: **{len(st.session_state.waitlist) * 15} मिनेट**")
            st.dataframe(pd.DataFrame(st.session_state.waitlist), hide_index=True, use_container_width=True)
            if st.button("✅ पहिलो guest लाई बोलाउनुहोस्"):
                st.success(f"{st.session_state.waitlist.pop(0)['Guest']} लाई बोलाउनुहोस्!")
                st.rerun()
    running_count = sum(1 for cart in st.session_state.carts.values() if cart)
    st.write(f"**All Tables** · **Running Orders: {running_count}** · **Completed Orders: {len(st.session_state.sales)}** · 🟢 Help")
    if not st.session_state.get("show_menu"):
        st.write("**SELECT TABLE / Section छान्नुहोस्**")
        section_options = ["Terrace", "Section 1", "Section 2", "Takeaway / Delivery"]
        if st.session_state.get("section_pick") not in section_options:
            st.session_state.section_pick = "Section 1"
        for sec_name in section_options:
            label = f"● {sec_name}" if st.session_state.section_pick == sec_name else sec_name
            if st.button(label, key=f"section_{sec_name}", use_container_width=True):
                st.session_state.section_pick = sec_name
                st.rerun()
        section = st.session_state.section_pick
        if section == "Takeaway / Delivery":
            choices = ["Takeaway", "Delivery"]
        else:
            choices = [f"{section} · Table {number}" for number in SECTIONS[section]]
        st.caption(f"🟠 Order भएको: {sum(1 for c in choices if st.session_state.carts.get(c))} / {len(choices)} table · 🟢 खाली: {len(choices)-sum(1 for c in choices if st.session_state.carts.get(c))} · ⚪ Reserved: {sum(1 for c in choices if c in st.session_state.reserved_tables)}")
        only_occupied = st.checkbox("🟠 Order भएको table मात्र", key="only_occupied")
        if only_occupied:
            choices = [choice for choice in choices if st.session_state.carts.get(choice)]
            if not choices:
                st.info("यो section मा order भएको table छैन।")
        grid = st.columns(6)
        for i, choice in enumerate(choices):
            occupied = bool(st.session_state.carts.get(choice))
            label = choice.split("Table ")[-1] if "Table " in choice else choice
            status_icon = '🔵' if choice in st.session_state.printed_tables else ('🟠' if choice in st.session_state.updated_tables else ('⚪' if choice in st.session_state.reserved_tables else '🟢'))
            table_total = sum(d["qty"] * d["price"] for d in st.session_state.carts.get(choice, {}).values())
            amount_text = f"\nQAR {table_total:.0f}" if occupied and table_total else ""
            with grid[i % 6]:
                if st.button(f"{status_icon} {label}{amount_text}", key=f"table_{choice}", use_container_width=True):
                    st.session_state.selected_table = choice
                    st.session_state.show_menu = True
                    st.rerun()
        with st.expander("🪑 View Floor Plan"):
            for name, numbers in SECTIONS.items():
                st.write(f"**{name}:** " + " · ".join(numbers))
    table = st.session_state.selected_table
    st.caption(f"{table} · 🟢 खाली · 🟠 Update भएको · 🔵 Print भएको · ⚪ reserved")
    if st.session_state.get("show_menu"):
        st.subheader(f"🍽️ {table}")
        b1, b2, b3 = st.columns(3)
        if b1.button("⬅️ Table", use_container_width=True):
            st.session_state.show_menu = False
            st.rerun()
        if b2.button("⚪ खाली गर्नुहोस्", use_container_width=True):
            st.session_state.carts[table] = {}
            st.session_state.printed_tables.discard(table)
            st.session_state.updated_tables.discard(table)
            st.session_state.reserved_tables.discard(table)
            st.session_state.show_menu = False
            st.rerun()
        update_clicked = b3.button("✔ Update", use_container_width=True)
        reserve_label = "⚪ Reserved छ — हटाउनुहोस्" if table in st.session_state.reserved_tables else "⚪ Reserve गर्नुहोस्"
        if st.button(reserve_label, key=f"reserve_{table}", use_container_width=True):
            if table in st.session_state.reserved_tables:
                st.session_state.reserved_tables.discard(table)
            else:
                st.session_state.reserved_tables.add(table)
            st.rerun()
    else:
        st.info("👆 Table थिच्नुहोस्, menu खुल्छ।")
        update_clicked = False
    if st.session_state.get("show_menu"):
        c2, c3 = st.columns(2)
        waiter = c2.text_input("Waiter को नाम", value=current_user)
        guest_count = c3.number_input("Covers / Guest कति जना?", 1, 50, 2)
        st.text_input("👤 Guest को नाम", key=f"guest_name_{table}", placeholder="जस्तै: Mr. Ahmed")
        course = st.selectbox("🍽️ Course", ["Starter", "Main", "Dessert", "सबै सँगै"], key=f"course_{table}")
        if 16 <= datetime.datetime.now().hour < 19:
            st.info("🕓 Happy Hour! Discount panel मा 10% छान्नुहोस्।")
        menu = st.session_state.menu
        search = st.text_input("Search", placeholder="🔎 Search Menu", label_visibility="collapsed")
        n1, n2 = st.columns(2)
        if n1.button("🏷️ Add Notes", use_container_width=True):
            st.session_state[f"show_note_{table}"] = not st.session_state.get(f"show_note_{table}", False)
        if n2.button("+ Discount", use_container_width=True):
            st.session_state[f"show_discount_{table}"] = not st.session_state.get(f"show_discount_{table}", False)
        if st.session_state.get(f"show_note_{table}"):
            st.text_input("📝 Kitchen / Bar note", key=f"note_{table}")
        if st.session_state.get(f"show_discount_{table}"):
            d1, d2 = st.columns(2)
            d1.number_input("Discount %", 0.0, 100.0, 0.0, key=f"discount_pct_{table}")
            d2.number_input("Discount QAR", 0.0, value=0.0, key=f"discount_qar_{table}")
            disc_cols = st.columns(4)
            for disc_col, pct in zip(disc_cols, [0, 5, 10, 15]):
                disc_col.button(f"{pct}%", key=f"disc_quick_{table}_{pct}",
                                on_click=lambda table=table, pct=pct: st.session_state.update({f"discount_pct_{table}": float(pct)}),
                                use_container_width=True)
        st.caption("🏠 Menu Categories")
        categories = ["FOOD MENU", "BEVERAGES", "DESSERTS", "ZERO ITEMS"]
        for cat in categories:
            with st.expander(f"📁 {cat}", expanded=False):
                shown = menu[menu["Available"] == True]
                shown = shown[(shown["Category"] == cat) | ((cat == "BEVERAGES") & (shown["Category"] == "DRINKS"))]
                if search:
                    shown = shown[shown["Item"].str.contains(search, case=False, na=False)]
                cols = st.columns(3)
                for i, (_, row) in enumerate(shown.iterrows()):
                    with cols[i % 3]:
                        if str(row["Item"]).startswith("Beef"):
                            if st.button(f"{row['Item']}\nQAR {row['Price']:.0f}", key=f"add_{row['Item']}", use_container_width=True):
                                st.session_state.pending_beef = (row["Item"], float(row["Price"]))
                                st.rerun()
                        else:
                            st.button(f"{row['Item']}\nQAR {row['Price']:.0f}", key=f"add_{row['Item']}",
                                      on_click=add_item, args=(table, row["Item"], row["Price"]), use_container_width=True)
                if cat == "FOOD MENU" and st.session_state.get("pending_beef"):
                    beef_name, beef_price = st.session_state.pending_beef
                    st.markdown(f"<h3 style='color:#1d8a5f'>{beef_name}</h3>", unsafe_allow_html=True)
                    if "modifier_tab" not in st.session_state:
                        st.session_state.modifier_tab = "Meat Cooking"
                    left, right = st.columns([1, 2])
                    if left.button("✱ Meat Cooking", use_container_width=True):
                        st.session_state.modifier_tab = "Meat Cooking"; st.rerun()
                    if left.button("✱ Platter", use_container_width=True):
                        st.session_state.modifier_tab = "Platter"; st.rerun()
                    if st.session_state.modifier_tab == "Meat Cooking":
                        right.write("**Meat Cooking**\n\nPlease choose 1.")
                        cooking = right.radio("Meat Cooking", ["Blue", "Rare", "Medium Rare", "Medium", "Medium Well", "Well Done"], index=3, key="cook_pick", label_visibility="collapsed")
                        platter = st.session_state.get("platter_pick", "Single")
                    else:
                        right.write("**Platter**\n\nPlease choose 1.")
                        platter = right.radio("Platter", ["Single", "Double A", "Double B", "Double C", "Triple"], key="platter_pick", label_visibility="collapsed")
                        cooking = st.session_state.get("cook_pick", "Medium")
                    cxl, addb = st.columns(2)
                    if cxl.button("Cancel", use_container_width=True):
                        st.session_state.pending_beef = None; st.rerun()
                    if addb.button("Add modifiers", type="primary", use_container_width=True):
                        add_item(table, f"{beef_name} ({cooking} · {platter})", beef_price)
                        st.session_state.pending_beef = None
                        st.rerun()
        act1, act2, act3 = st.columns(3)
        move_to = act1.selectbox("Move Order to", [t for t in TABLES if t != table], key=f"move_{table}")
        if act2.button("↔️ Move Order"):
            for item, data in st.session_state.carts[table].items():
                target = st.session_state.carts[move_to]
                target[item] = {"qty": target.get(item, {"qty": 0})["qty"] + data["qty"], "price": data["price"],
                                "note": data.get("note", "") or target.get(item, {}).get("note", "")}
            st.session_state.carts[table] = {}
            st.session_state.selected_table = move_to
            st.rerun()
        act3.info(f"Split Table: bill {guest_count} जनामा बाँड्दा प्रति व्यक्ति हिसाब Bill tab मा देखिन्छ।")
        rows = cart_rows(table)
        st.markdown(f"<div style='background:#f3f3f3;border:1px solid #ddd;padding:8px'><b>{table}</b> / Order Number: {st.session_state.next_order} / Staff: {waiter}</div>", unsafe_allow_html=True)
        h1, h2, h3 = st.columns(3)
        h1.markdown(f"<div style='background:#1d6fb8;color:white;text-align:center;padding:10px;border-radius:6px;font-weight:700'>Covers: {int(guest_count)}</div>", unsafe_allow_html=True)
        if h2.button("Split Table", use_container_width=True):
            st.session_state[f"show_split_{table}"] = not st.session_state.get(f"show_split_{table}", False)
        if h3.button("🖨️ Print Bill", use_container_width=True):
            st.session_state[f"show_bill_{table}"] = True
        if rows.empty:
            st.info("अहिले order खाली छ। माथि item थिच्नुहोस्।")
        else:
            html_rows = "".join(f"<tr><td style='color:#1d6fb8'>{r['Item']}</td><td>{int(r['Qty'])}</td><td>{r['Price']:.2f}</td><td>{r['Total']:.2f}</td></tr>" for _, r in rows.iterrows())
            st.markdown(f"<table style='width:100%;border-collapse:collapse;background:white'><tr style='color:#555'><th align='left'>Item Name</th><th>QTY</th><th>Price</th><th>Subtotal</th></tr>{html_rows}</table>", unsafe_allow_html=True)
            for _, row in rows.iterrows():
                item_note = st.session_state.carts[table][row["Item"]].get("note", "")
                if st.button(f"📝 {row['Item']}", key=f"item_note_btn_{table}_{row['Item']}", use_container_width=True):
                    note_key = f"show_item_note_{table}_{row['Item']}"
                    st.session_state[note_key] = not st.session_state.get(note_key, False)
                if item_note:
                    st.caption(f"📝 {item_note}")
                if st.session_state.get(f"show_item_note_{table}_{row['Item']}"):
                    new_note = st.text_input(f"Note — {row['Item']}", value=item_note,
                                             key=f"item_note_input_{table}_{row['Item']}",
                                             placeholder="जस्तै: no onion, extra sauce, allergy")
                    st.session_state.carts[table][row["Item"]]["note"] = new_note
                    chip_cols = st.columns(6)
                    for chip_col, chip in zip(chip_cols, ["No onion", "Extra sauce", "Less spicy", "Allergy", "Hurry", "Birthday 🎂"]):
                        chip_col.button(chip, key=f"chip_{table}_{row['Item']}_{chip}",
                                        on_click=add_quick_note, args=(table, row["Item"], chip),
                                        use_container_width=True)
                b, e, c = st.columns(3)
                b.button("➖", key=f"minus_{table}_{row['Item']}", on_click=change_qty, args=(table, row["Item"], -1), use_container_width=True)
                if e.button("❌", key=f"delete_{table}_{row['Item']}", use_container_width=True):
                    st.session_state.carts[table].pop(row["Item"], None)
                    st.rerun()
                c.button("➕", key=f"plus_{table}_{row['Item']}", on_click=change_qty, args=(table, row["Item"], 1), use_container_width=True)
            st.metric("Order Total", f"QAR {rows['Total'].sum():.2f}")
            note = st.session_state.get(f"note_{table}", "")
            if update_clicked:
                cat_map = {str(r.Item): str(r.Category) for r in menu.itertuples()}
                for dest, cats in [("👨‍🍳 Kitchen", ("FOOD MENU", "DESSERTS", "ZERO ITEMS")), ("🍸 Bar", ("BEVERAGES", "DRINKS"))]:
                    dest_rows = [r for r in rows.itertuples() if cat_map.get(str(r.Item).split(" (")[0], "FOOD MENU") in cats]
                    if dest_rows:
                        item_notes = [f"{r.Item}: {st.session_state.carts[table][r.Item].get('note', '')}"
                                      for r in dest_rows
                                      if st.session_state.carts[table][r.Item].get("note", "")]
                        full_note = " · ".join([n for n in [f"Course: {course}", note] + item_notes if n])
                        st.session_state.orders.append({
                            "Order": st.session_state.next_order, "Time": datetime.datetime.now().strftime("%H:%M"),
                            "Table": table, "Waiter": waiter, "Guests": int(guest_count), "Destination": dest,
                            "Items": ", ".join(
                                f"{r.Item} x{r.Qty}" + (f" (📝 {st.session_state.carts[table][r.Item].get('note', '')})"
                                                       if st.session_state.carts[table][r.Item].get("note", "") else "")
                                for r in dest_rows),
                            "Total": float(sum(r.Total for r in dest_rows)), "Note": full_note, "Status": "नयाँ"})
                        st.session_state.next_order += 1
                st.session_state.updated_tables.add(table)
                st.session_state.show_menu = False
                st.rerun()
            if st.session_state.get(f"show_split_{table}"):
                st.info(f"Split Table: {int(guest_count)} जना · प्रति व्यक्ति QAR {float(rows['Total'].sum())/max(int(guest_count),1):.2f}")
            with st.expander("📁 🧾 Bill / Print / Settle", expanded=st.session_state.get(f"show_bill_{table}", False)):
                sub_total = float(rows["Total"].sum())
                discount_amt = sub_total * float(st.session_state.get(f"discount_pct_{table}", 0.0)) / 100 + float(st.session_state.get(f"discount_qar_{table}", 0.0))
                total_bill = max(sub_total - discount_amt, 0.0)
                bill_rows = "".join(f"<tr><td>{r['Item']}</td><td>{int(r['Qty'])}</td><td align='right'>{r['Total']:.0f}</td></tr>" for _, r in rows.iterrows())
                st.markdown(f"<div style='background:white;border:1px solid #ddd;border-radius:10px;padding:12px'><table style='width:100%'><tr style='color:#666'><th align='left'>Item Name</th><th>QTY</th><th align='right'>Price</th></tr>{bill_rows}</table><hr><div align='right'>SUB TOTAL&nbsp;&nbsp; {sub_total:.2f}</div><div align='right'>Discount&nbsp;&nbsp; -{discount_amt:.2f}</div><div align='right'><b>TOTAL&nbsp;&nbsp; QAR {total_bill:.2f}</b></div></div>", unsafe_allow_html=True)
                st.caption(f"Split Bill: प्रति व्यक्ति QAR {total_bill/max(int(guest_count),1):.2f}")
                bill_text = "\n".join([f"{table}", *[f"{r['Item']} x{r['Qty']}  QAR {r['Total']:.2f}" for _, r in rows.iterrows()], f"TOTAL QAR {total_bill:.2f}"])
                if st.download_button("Print", bill_text, file_name="bill.txt", use_container_width=True):
                    st.session_state.printed_tables.add(table)
                pay1, pay2, pay3 = st.columns(3)
                cash_amt = pay1.number_input("Cash", 0.0, step=1.0, key=f"cash_{table}")
                card_amt = pay2.number_input("Card", 0.0, step=1.0, key=f"card_{table}")
                qr_amt = pay3.number_input("QR", 0.0, step=1.0, key=f"qr_{table}")
                paid_amt = cash_amt + card_amt + qr_amt
                st.write(f"Paid: QAR {paid_amt:.2f} · Balance: QAR {max(total_bill-paid_amt,0):.2f} · Change फिर्ता: QAR {max(paid_amt-total_bill,0):.2f}")
                if st.button("✅ Settle / Table खाली", type="primary", disabled=paid_amt < total_bill, use_container_width=True):
                    st.session_state.sales.append({"Time": datetime.datetime.now().strftime("%H:%M"), "Table": table, "Total": total_bill, "Cash": cash_amt, "Card": card_amt, "QR": qr_amt})
                    st.session_state.carts[table] = {}
                    st.session_state.printed_tables.discard(table)
                    st.session_state.updated_tables.discard(table)
                    st.session_state.show_menu = False
                    st.rerun()

with kitchen_tab:
    if current_role not in ("Kitchen", "Service", "Manager"): st.warning("यो role लाई Kitchen permission छैन।")
    st.subheader("👨‍🍳 Kitchen / 🍸 Bar Orders")
    ready_count = sum(1 for order in st.session_state.orders if order.get("Status") == "तयार")
    new_count = sum(1 for order in st.session_state.orders if order.get("Status") == "नयाँ")
    st.write(f"🆕 नयाँ order: **{new_count}** · ✅ तयार: **{ready_count}**")
    components.html("<button onclick='window.parent.print()' style='width:100%;padding:12px;font-size:17px;border-radius:10px;'>🖨️ Kitchen order print</button>", height=55)
    components.html("<button onclick='new Audio(\"https://actions.google.com/sounds/v1/alarms/beep_short.ogg\").play()' style='width:100%;padding:10px;border-radius:10px;'>🔔 Order sound test</button>", height=50)
    if st.checkbox("🔄 Kitchen auto-refresh (30 सेकेन्ड)", key="kitchen_auto_refresh"):
        components.html("<script>setTimeout(()=>window.parent.location.reload(),30000)</script>", height=0)
    if st.button("🧹 दिइसकेको order हटाउनुहोस्"):
        st.session_state.orders = [order for order in st.session_state.orders if order.get("Status") != "दिइसक्यो"]
        st.rerun()
    if not st.session_state.orders:
        st.info("Kitchen मा order छैन।")
    kitchen_search = st.text_input("🔎 Order खोज्नुहोस्", placeholder="Table, waiter वा item", key="kitchen_search")
    for i, order in enumerate(st.session_state.orders):
        if kitchen_search and kitchen_search.lower() not in str(order).lower():
            continue
        with st.expander(f"{order.get('Destination','👨‍🍳 Kitchen')} · Order {order['Order']} · {order['Table']} · {order['Status']}", expanded=order["Status"] != "तयार"):
            try:
                order_dt = datetime.datetime.strptime(order["Time"], "%H:%M").replace(
                    year=datetime.datetime.now().year, month=datetime.datetime.now().month,
                    day=datetime.datetime.now().day)
                elapsed_min = max(int((datetime.datetime.now() - order_dt).total_seconds() // 60), 0)
            except Exception:
                elapsed_min = 0
            timer_text = f"⏱️ {elapsed_min} min"
            if elapsed_min >= 15 and order["Status"] not in ("तयार", "दिइसक्यो"):
                timer_text += " · 🔴 Done Soon!"
            st.write(f"**Time:** {order['Time']} · {timer_text} · **Waiter:** {order['Waiter']} · **Guests:** {order['Guests']}")
            st.write(order["Items"])
            if order["Note"]:
                if "allergy" in order["Note"].lower():
                    st.error(f"🔴 ALLERGY! {order['Note']}")
                else:
                    st.warning(order["Note"])
            status = st.selectbox("Status", ["नयाँ", "बनाउँदै", "तयार", "दिइसक्यो"],
                                  index=["नयाँ", "बनाउँदै", "तयार", "दिइसक्यो"].index(order["Status"]),
                                  key=f"status_{i}")
            st.session_state.orders[i]["Status"] = status
            void_reason = st.selectbox("Void कारण", ["Guest ले cancel", "गल्ती order", "Item सकियो", "धेरै ढिलो"], key=f"void_reason_{i}")
            if st.button("🔁 Repeat Order", key=f"repeat_{i}"):
                repeat_order = dict(order)
                repeat_order["Order"] = st.session_state.next_order
                repeat_order["Time"] = datetime.datetime.now().strftime("%H:%M")
                repeat_order["Status"] = "नयाँ"
                st.session_state.orders.append(repeat_order)
                st.session_state.next_order += 1
                st.rerun()
            if st.button("❌ Order Void गर्नुहोस्", key=f"void_{i}"):
                st.session_state.orders[i]["Status"] = "दिइसक्यो"
                st.session_state.orders[i]["Note"] = (order["Note"] + " · " if order["Note"] else "") + f"VOID: {void_reason}"
                st.rerun()

with bill_tab:
    if current_role not in ("Cashier", "Manager"): st.warning("यो role लाई Payment permission छैन।")
    table = st.selectbox("Bill को Table", TABLES, index=TABLES.index(st.session_state.selected_table), key="bill_table")
    rows = cart_rows(table)
    if rows.empty:
        st.info("यो table मा bill बनाउने order छैन।")
    else:
        st.dataframe(rows, hide_index=True, use_container_width=True)
        subtotal = float(rows["Total"].sum())
        c1, c2, c3 = st.columns(3)
        discount_pct = c1.number_input("Discount %", 0.0, 100.0, 0.0)
        service_pct = c2.number_input("Service charge %", 0.0, 30.0, 0.0)
        tips = c3.number_input("Tips QAR", 0.0, value=0.0)
        d1, d2 = st.columns(2)
        discount_qar = d1.number_input("Discount QAR / Fixed", 0.0, value=0.0)
        tax_pct = d2.number_input("Tax %", 0.0, 30.0, 0.0)
        discount = min(subtotal, subtotal * discount_pct / 100 + discount_qar)
        service = (subtotal - discount) * service_pct / 100
        tax = (subtotal - discount) * tax_pct / 100
        grand = subtotal - discount + service + tax + tips
        a, b, c, d = st.columns(4)
        a.metric("Subtotal", f"{subtotal:.2f}"); b.metric("Discount", f"-{discount:.2f}")
        c.metric("Service + Tax", f"{service+tax:.2f}"); d.metric("तिर्ने जम्मा", f"QAR {grand:.2f}")
        split_people = st.number_input("Split Table / कति जनामा बाँड्ने?", 1, 50, 2)
        st.metric("प्रति व्यक्ति तिर्ने", f"QAR {grand/split_people:.2f}")
        with st.expander("🖨️ Print Bill Preview", expanded=True):
            preview = rows[["Item", "Qty", "Price"]].copy()
            st.dataframe(preview, hide_index=True, use_container_width=True)
            st.write(f"SUB TOTAL: {subtotal:.2f}")
            st.markdown(f"### TOTAL QAR {grand:.2f}")
            st.write("Split Bill: " + " · ".join(f"Person {i+1}: QAR {grand/split_people:.2f}" for i in range(int(split_people))))
        st.subheader("💳 Payment System")
        st.caption("एउटै bill Cash + Card + QR मिलाएर पनि तिर्न मिल्छ।")
        p1, p2, p3 = st.columns(3)
        cash_paid = p1.number_input("💵 Cash QAR", 0.0, value=0.0)
        card_paid = p2.number_input("💳 Card QAR", 0.0, value=0.0)
        qr_paid = p3.number_input("📱 QR QAR", 0.0, value=0.0)
        qr_ref = st.text_input("📱 QR Reference / Transaction ID (QR बाट तिरेमा)")
        card_type = st.radio("Card type", ["Visa", "Mastercard", "American Express", "Other Card"], horizontal=True)
        paid = cash_paid + card_paid + qr_paid
        payment = " + ".join(name for name, amount in [("Cash", cash_paid), (card_type, card_paid), ("QR", qr_paid)] if amount > 0) or "No payment"
        m1, m2, m3 = st.columns(3)
        m1.metric("तिरेको जम्मा", f"QAR {paid:.2f}")
        m2.metric("बाँकी / Balance", f"QAR {max(grand-paid,0):.2f}")
        m3.metric("फिर्ता दिने / Change", f"QAR {max(paid-grand,0):.2f}")
        st.caption(f"💡 Tip सुझाव: 5% = QAR {grand*0.05:.2f} · 10% = QAR {grand*0.10:.2f} · 15% = QAR {grand*0.15:.2f}")
        if paid < grand:
            st.error("पैसा पुगेन, balance बाँकी छ।")
        else:
            st.success("Payment पूरा भयो ✅")
        receipt = (f"Restaurant POS\nBill No: {len(st.session_state.sales)+1} · {datetime.datetime.now():%Y-%m-%d %H:%M}\n{table}\n" +
                   "\n".join(f"{r.Item} x{r.Qty} = {r.Total:.2f}" for r in rows.itertuples()) +
                   f"\nSubtotal {subtotal:.2f}\nDiscount -{discount:.2f}\nService {service:.2f}\nTips {tips:.2f}\nTOTAL QAR {grand:.2f}\nCash {cash_paid:.2f}\n{card_type} {card_paid:.2f}\nQR {qr_paid:.2f}\nChange {max(paid-grand,0):.2f}\nGuest: {st.session_state.get(f"guest_name_{table}", "")}\nStaff: {current_user}\nधन्यवाद! फेरि आउनुहोस् 🙏")
        st.download_button("🧾 Bill download", receipt, file_name=f"bill-{table}.txt")
        bill_html = "<html><head><meta charset='utf-8'><style>body{font-family:Arial;max-width:420px;margin:auto}table{width:100%}td,th{padding:6px;border-bottom:1px solid #ddd}.total{font-size:22px;font-weight:bold;text-align:right}</style></head><body>"
        bill_html += f"<h2>Entrecôte Café de Paris - Msheireb</h2><p>Bill No: {len(st.session_state.sales)+1} · {datetime.datetime.now():%Y-%m-%d %H:%M} · {table} · Staff: {current_user}</p><table><tr><th>Item Name</th><th>QTY</th><th>Price</th></tr>"
        bill_html += "".join(f"<tr><td>{r.Item}</td><td>{r.Qty}</td><td>{r.Price:.2f}</td></tr>" for r in rows.itertuples())
        bill_html += f"</table><p>SUB TOTAL {subtotal:.2f}</p><p class='total'>TOTAL QAR {grand:.2f}</p><p>Cash {cash_paid:.2f} · {card_type} {card_paid:.2f} · QR {qr_paid:.2f}</p><p style='text-align:center'>धन्यवाद! फेरि आउनुहोस् 🙏</p><script>window.print()</script></body></html>"
        st.download_button("Print", bill_html, file_name=f"print-bill-{table}.html", mime="text/html")
        receipt_copies = st.number_input("🧾 Receipt कति copy?", 1, 5, value=1, key="receipt_copies")
        components.html(f"<button onclick='for(let i=0;i<{receipt_copies};i++)window.parent.print()' style='width:100%;padding:14px;font-size:18px;border-radius:10px;'>🖨️ Direct Print गर्नुहोस्</button><p style='text-align:center'>Print screen मा printer रोज्नुहोस्</p>", height=90)
        if st.button("✅ Payment सकियो / Table खाली गर्नुहोस्", type="primary", disabled=paid < grand):
            st.session_state.sales.append({
                "Time": datetime.datetime.now().strftime("%H:%M"), "Table": table,
                "Items": ", ".join(f"{r.Item} x{r.Qty}" for r in rows.itertuples()),
                "Subtotal": subtotal, "Discount": discount, "Service": service,
                "Tips": tips, "Total": grand, "Payment": payment, "Cash": cash_paid, "Card": card_paid, "Card Type": card_type if card_paid else "", "QR": qr_paid, "QR Ref": qr_ref, "Staff": current_user})
            st.session_state.carts[table] = {}
            st.success("Payment save भयो, table खाली भयो ✅")
            st.rerun()

with report_tab:
    if current_role not in ("Cashier", "Manager"): st.warning("यो role लाई Report permission छैन।")
    sales = pd.DataFrame(st.session_state.sales)
    if sales.empty:
        st.info("आजको sale अझै छैन।")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("जम्मा बिक्री", f"QAR {sales['Total'].sum():.2f}")
        c2.metric("Bill संख्या", len(sales))
        c3.metric("Cash", f"QAR {sales.get('Cash', pd.Series(dtype=float)).sum():.2f}")
        c4.metric("Card / QR", f"QAR {sales.get('Card', pd.Series(dtype=float)).sum() + sales.get('QR', pd.Series(dtype=float)).sum():.2f}")
        avg_bill = sales['Total'].sum() / max(len(sales), 1)
        st.metric("🧾 औसत Bill", f"QAR {avg_bill:.2f}")
        st.dataframe(sales, hide_index=True, use_container_width=True)
        item_counts = {}
        for items_text in sales.get("Items", pd.Series(dtype=str)).dropna():
            for part in str(items_text).split(", "):
                if " x" in part:
                    name, qty_text = part.rsplit(" x", 1)
                    try:
                        item_counts[name] = item_counts.get(name, 0) + int(qty_text)
                    except ValueError:
                        pass
        if item_counts:
            st.subheader("🏆 आज सबैभन्दा धेरै बिकेको")
            top_items = sorted(item_counts.items(), key=lambda pair: pair[1], reverse=True)[:5]
            for rank, (name, qty) in enumerate(top_items, start=1):
                st.write(f"{rank}. **{name}** — {qty} वटा")
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            sales.to_excel(writer, sheet_name="Daily Sales", index=False)
        st.download_button("📥 Daily report Excel", buffer.getvalue(), file_name="daily-pos-report.xlsx")
        z_text = (f"Z REPORT\nDate: {datetime.date.today()}\nBills: {len(sales)}\n"
                  f"Total Sales: QAR {sales['Total'].sum():.2f}\n"
                  f"Cash: QAR {sales.get('Cash', pd.Series(dtype=float)).sum():.2f}\n"
                  f"Card/QR: QAR {sales.get('Card', pd.Series(dtype=float)).sum() + sales.get('QR', pd.Series(dtype=float)).sum():.2f}\n"
                  f"Average Bill: QAR {avg_bill:.2f}\nStaff: {current_user}\nधन्यवाद! फेरि आउनुहोस् 🙏")
        st.download_button("🧾 Z Report download", z_text, file_name="z-report.txt")
        last_sale = sales.iloc[-1]
        st.download_button("🖨️ अन्तिम Bill फेरि download", "\n".join(f"{k}: {v}" for k, v in last_sale.items()), file_name="last-bill.txt")
        opening_cash = st.number_input("💵 Opening Cash QAR", 0.0, value=0.0, key="opening_cash")
        expected_cash = opening_cash + sales.get('Cash', pd.Series(dtype=float)).sum()
        st.metric("💰 Drawer मा हुनुपर्ने Cash", f"QAR {expected_cash:.2f}")
        counted_cash = st.number_input("🧮 गनेको Cash QAR", 0.0, value=0.0, key="counted_cash")
        cash_diff = counted_cash - expected_cash
        if counted_cash > 0:
            st.write(f"फरक: **QAR {cash_diff:.2f}** " + ("✅ मिल्यो" if abs(cash_diff) < 0.01 else "⚠️ मिलेन"))
        petty_expense = st.number_input("🧾 Petty Expense / सानो खर्च QAR", 0.0, value=0.0, key="petty_expense")
        if petty_expense > 0:
            st.write(f"खर्चपछि drawer मा हुनुपर्ने: **QAR {expected_cash - petty_expense:.2f}**")
        sales_target = st.number_input("🎯 आजको Sales Target QAR", 0.0, value=5000.0, key="sales_target")
        if sales_target > 0:
            st.progress(min(sales['Total'].sum() / sales_target, 1.0))
            st.write(f"Target को **{sales['Total'].sum() / sales_target * 100:.0f}%** पुग्यो")
        if "Time" in sales.columns and len(sales):
            peak_hour = sales["Time"].astype(str).str[:2].value_counts().idxmax()
            st.write(f"⏰ सबैभन्दा busy समय: **{peak_hour}:00 बजे**")
        payment_chart = pd.DataFrame({"Payment": ["Cash", "Card", "QR"], "QAR": [sales.get('Cash', pd.Series(dtype=float)).sum(), sales.get('Card', pd.Series(dtype=float)).sum(), sales.get('QR', pd.Series(dtype=float)).sum()]}).set_index("Payment")
        st.bar_chart(payment_chart)
    if st.session_state.orders:
        st.subheader("🧑‍🍳 Waiter अनुसार Order")
        waiter_counts = {}
        for order in st.session_state.orders:
            waiter_counts[order.get("Waiter", "-")] = waiter_counts.get(order.get("Waiter", "-"), 0) + 1
        for waiter_name, count in sorted(waiter_counts.items(), key=lambda pair: pair[1], reverse=True):
            st.write(f"**{waiter_name}** — {count} order")
    if st.session_state.login_history:
        st.subheader("Staff Login History")
        st.dataframe(pd.DataFrame(st.session_state.login_history), hide_index=True)
    st.caption("अहिले data app खुलेको बेला मात्र रहन्छ। दिन सकिँदा Excel download गरेर राख्नुहोस्।")

with inventory_tab:
    if current_role not in ("Manager", "Cashier"): st.warning("Inventory Manager/Cashier ले हेर्ने हो।")
    st.subheader("📦 Inventory / Stock")
    stock_value = (st.session_state.inventory["Stock"] * st.session_state.inventory["Cost QAR"]).sum()
    st.metric("💰 Stock को जम्मा मूल्य", f"QAR {stock_value:.2f}")
    low = st.session_state.inventory[st.session_state.inventory["Stock"] <= st.session_state.inventory["Reorder Level"]]
    if not low.empty:
        st.error("⚠️ Stock सकिन लागेको: " + ", ".join(low["Item"].astype(str)))
        reorder_text = "\n".join(f"{row['Item']}: stock {row['Stock']}, reorder {row['Reorder Level']}" for _, row in low.iterrows())
        st.download_button("🛒 Reorder list download", reorder_text, file_name="reorder-list.txt")
    edited_inv = st.data_editor(st.session_state.inventory, num_rows="dynamic", hide_index=True,
                                use_container_width=True, key="inventory_editor")
    if st.button("Inventory save गर्नुहोस्"):
        st.session_state.inventory = edited_inv.dropna(subset=["Item"]).copy()
        st.success("Inventory save भयो ✅")
        st.rerun()
    st.subheader("Stock In / Out")
    inv_items = list(st.session_state.inventory["Item"].astype(str))
    if inv_items:
        stock_item = st.selectbox("Item", inv_items, key="stock_item")
        stock_qty = st.number_input("Quantity", 0.0, value=1.0)
        c_in, c_out = st.columns(2)
        if c_in.button("➕ Stock In / आयो"):
            idx = st.session_state.inventory.index[st.session_state.inventory["Item"] == stock_item][0]
            st.session_state.inventory.loc[idx, "Stock"] += stock_qty
            st.rerun()
        if c_out.button("➖ Stock Out / गयो"):
            idx = st.session_state.inventory.index[st.session_state.inventory["Item"] == stock_item][0]
            st.session_state.inventory.loc[idx, "Stock"] = max(0, st.session_state.inventory.loc[idx, "Stock"] - stock_qty)
            st.rerun()
    inv_buffer = io.BytesIO()
    with pd.ExcelWriter(inv_buffer, engine="openpyxl") as writer:
        st.session_state.inventory.to_excel(writer, sheet_name="Inventory", index=False)
        st.session_state.suppliers.to_excel(writer, sheet_name="Suppliers", index=False)
        pd.DataFrame(st.session_state.purchases).to_excel(writer, sheet_name="Purchase LPO", index=False)
    st.download_button("📥 Inventory + Supplier + LPO Excel", inv_buffer.getvalue(), file_name="inventory-supplier-lpo.xlsx")

with supplier_tab:
    if current_role != "Manager": st.warning("Supplier Manager ले मात्र change गर्न सक्छ।")
    st.subheader("🏢 Supplier / सामान दिने ठाउँ")
    with st.form("add_supplier"):
        sup_name = st.text_input("Supplier नाम")
        sup_person = st.text_input("Contact Person")
        sup_email = st.text_input("Email")
        sup_phone = st.text_input("Phone / Number")
        sup_place = st.text_input("Address / Place / ठाउँ")
        if st.form_submit_button("➕ Supplier Add गर्नुहोस्"):
            if sup_name:
                st.session_state.suppliers = pd.concat([st.session_state.suppliers, pd.DataFrame([{
                    "Supplier": sup_name, "Contact Person": sup_person, "Email": sup_email,
                    "Phone / Number": sup_phone, "Address / Place": sup_place}])], ignore_index=True)
                st.success("Supplier add भयो ✅")
                st.rerun()
            else:
                st.error("Supplier नाम लेख्नुहोस्।")
    edited_sup = st.data_editor(st.session_state.suppliers, num_rows="dynamic", hide_index=True,
                                use_container_width=True, key="supplier_editor")
    if st.button("Supplier save गर्नुहोस्"):
        st.session_state.suppliers = edited_sup.dropna(subset=["Supplier"]).copy()
        st.success("Supplier save भयो ✅")
        st.rerun()

with purchase_tab:
    if current_role != "Manager": st.warning("Purchase/LPO Manager ले मात्र बनाउने हो।")
    st.subheader("🧾 Purchase / LPO बनाउनुहोस्")
    supplier_names = list(st.session_state.suppliers["Supplier"].astype(str)) if not st.session_state.suppliers.empty else []
    if not supplier_names:
        st.info("पहिले Supplier tab मा supplier को नाम, email, number र ठाउँ add गर्नुहोस्।")
    else:
        lpo_supplier = st.selectbox("Supplier छान्नुहोस्", supplier_names)
        lpo_item = st.selectbox("सामान / Item", list(st.session_state.inventory["Item"].astype(str)) + ["Other"])
        if lpo_item == "Other":
            lpo_item = st.text_input("नयाँ सामानको नाम")
        lpo_qty = st.number_input("Quantity", 0.0, value=1.0)
        lpo_unit = st.selectbox("Unit", ["kg", "piece", "bottle", "box", "portion", "litre"])
        lpo_price = st.number_input("एउटाको मूल्य QAR", 0.0, value=0.0)
        lpo_date = st.date_input("चाहिने मिति / Delivery Date")
        lpo_note = st.text_area("Note / सामानको detail")
        lpo_total = lpo_qty * lpo_price
        st.metric("LPO Total", f"QAR {lpo_total:.2f}")
        if st.button("🧾 LPO बनाउनुहोस्", type="primary"):
            if lpo_item:
                st.session_state.purchases.append({
                    "LPO No": f"LPO-{st.session_state.lpo_counter}", "Date": str(datetime.date.today()),
                    "Supplier": lpo_supplier, "Item": lpo_item, "Qty": lpo_qty, "Unit": lpo_unit,
                    "Price QAR": lpo_price, "Total QAR": lpo_total, "Delivery Date": str(lpo_date),
                    "Note": lpo_note, "Status": "Draft", "Created By": current_user})
                st.session_state.lpo_counter += 1
                st.success("LPO बन्यो ✅")
                st.rerun()
    if st.session_state.purchases:
        purchases_df = pd.DataFrame(st.session_state.purchases)
        st.dataframe(purchases_df, hide_index=True, use_container_width=True)
        chosen_lpo = st.selectbox("Mail पठाउने / Received गर्ने LPO", list(purchases_df["LPO No"]))
        row = purchases_df[purchases_df["LPO No"] == chosen_lpo].iloc[0]
        supplier_row = st.session_state.suppliers[st.session_state.suppliers["Supplier"] == row["Supplier"]]
        supplier_email = supplier_row.iloc[0]["Email"] if not supplier_row.empty else ""
        mail_subject = f"Purchase Order {row['LPO No']} - Entrecote Cafe de Paris Msheireb"
        mail_body = (f"Dear {row['Supplier']},\\n\\nPlease supply the following item:\\n"
                     f"Item: {row['Item']}\\nQuantity: {row['Qty']} {row['Unit']}\\n"
                     f"Price: QAR {row['Price QAR']:.2f}\\nTotal: QAR {row['Total QAR']:.2f}\\n"
                     f"Delivery Date: {row['Delivery Date']}\\nNote: {row['Note']}\\n\\n"
                     f"LPO No: {row['LPO No']}\\nThank you,\\nEntrecote Cafe de Paris - Msheireb")
        st.text_area("Supplier लाई पठाउने Mail", mail_body, height=220)
        if supplier_email:
            st.link_button("📧 Supplier लाई Mail खोल्नुहोस्", f"mailto:{supplier_email}?subject={quote(mail_subject)}&body={quote(mail_body)}")
        else:
            st.warning("Supplier को email छैन। Supplier tab मा email add गर्नुहोस्।")
        c_sent, c_received = st.columns(2)
        if c_sent.button("📧 Mail पठाइसकेको / Sent"):
            for purchase in st.session_state.purchases:
                if purchase["LPO No"] == chosen_lpo:
                    purchase["Status"] = "Sent"
            st.rerun()
        if c_received.button("✅ सामान आयो / Received"):
            for purchase in st.session_state.purchases:
                if purchase["LPO No"] == chosen_lpo and purchase["Status"] != "Received":
                    purchase["Status"] = "Received"
                    match = st.session_state.inventory["Item"] == purchase["Item"]
                    if match.any():
                        idx = st.session_state.inventory.index[match][0]
                        st.session_state.inventory.loc[idx, "Stock"] += purchase["Qty"]
                    else:
                        st.session_state.inventory = pd.concat([st.session_state.inventory, pd.DataFrame([{
                            "Item": purchase["Item"], "Stock": purchase["Qty"], "Unit": purchase["Unit"],
                            "Reorder Level": 0, "Cost QAR": purchase["Price QAR"], "Supplier": purchase["Supplier"]}])], ignore_index=True)
            st.success("सामान Inventory मा add भयो ✅")
            st.rerun()


with call_tab:
    st.subheader("📞 Call Center / CRM")
    st.caption("Customer को Mobile / Telephone Number हालेर search गर्नुहोस्।")
    search_number = st.text_input("Enter Customer Mobile or Telephone Number")
    if search_number:
        found = st.session_state.customers[st.session_state.customers["Mobile / Telephone"].astype(str).str.contains(search_number, na=False)]
        if found.empty:
            st.info("Customer भेटिएन, तल नयाँ add गर्नुहोस्।")
        else:
            st.dataframe(found, hide_index=True, use_container_width=True)
    with st.form("add_customer"):
        cust_name = st.text_input("Customer नाम")
        cust_phone = st.text_input("Mobile / Telephone", value=search_number)
        cust_place = st.text_input("Address / Place / ठाउँ")
        cust_note = st.text_input("Note")
        if st.form_submit_button("➕ Customer Add गर्नुहोस्"):
            if cust_name and cust_phone:
                st.session_state.customers = pd.concat([st.session_state.customers, pd.DataFrame([{
                    "Name": cust_name, "Mobile / Telephone": cust_phone,
                    "Address / Place": cust_place, "Note": cust_note}])], ignore_index=True)
                st.success("Customer add भयो ✅")
                st.rerun()
            else:
                st.error("नाम र number चाहिन्छ।")
    if not st.session_state.customers.empty:
        st.dataframe(st.session_state.customers, hide_index=True, use_container_width=True)


with menu_tab:
    if current_role != "Manager": st.warning("Menu setup Manager ले मात्र change गर्न सक्छ।")
    st.subheader("🍽️ Menu Setup")
    st.write(f"जम्मा item: **{len(st.session_state.menu)}** · Available: **{int(st.session_state.menu['Available'].sum())}**")
    st.caption("Item, मूल्य र Available आफै मिलाउनुहोस्। नयाँ row पनि थप्न मिल्छ।")
    zero_price = st.session_state.menu[(st.session_state.menu["Price"] <= 0) & (st.session_state.menu["Category"] != "ZERO ITEMS")]
    if not zero_price.empty:
        st.warning(f"⚠️ मूल्य 0 भएको item: {len(zero_price)} वटा — " + ", ".join(zero_price["Item"].astype(str).head(5)))
    duplicate_items = st.session_state.menu["Item"].dropna().astype(str).str.lower()
    duplicate_names = duplicate_items[duplicate_items.duplicated()].unique()
    if len(duplicate_names):
        st.error("⚠️ दोहोरिएको item: " + ", ".join(duplicate_names))
    st.write("**🚫 86 / सकिएको item**")
    item_names = [str(name) for name in st.session_state.menu["Item"].dropna()]
    if item_names:
        pick_86 = st.selectbox("Item छान्नुहोस्", item_names, key="pick_86")
        row_86 = st.session_state.menu[st.session_state.menu["Item"] == pick_86].iloc[0]
        label_86 = "✅ फेरि Available गर्नुहोस्" if not bool(row_86["Available"]) else "🚫 86 गर्नुहोस् (सकियो)"
        if st.button(label_86, key="toggle_86", use_container_width=True):
            mask = st.session_state.menu["Item"] == pick_86
            st.session_state.menu.loc[mask, "Available"] = not bool(row_86["Available"])
            st.rerun()
    price_percent = st.number_input("📈 सबै मूल्य कति % बढाउने?", 0.0, 50.0, value=0.0, key="price_percent")
    if price_percent > 0 and st.button("सबै मूल्य बढाउनुहोस्"):
        st.session_state.menu["Price"] = (st.session_state.menu["Price"] * (1 + price_percent / 100)).round(2)
        st.rerun()
    edited = st.data_editor(st.session_state.menu, num_rows="dynamic", hide_index=True,
                            use_container_width=True, key="menu_editor")
    menu_text = "\n".join(f"{row['Item']} - QAR {row['Price']:.2f}" for _, row in st.session_state.menu.iterrows() if row.get("Available", True))
    st.download_button("🖨️ Menu list download", menu_text, file_name="menu-list.txt")
    if st.button("Menu save गर्नुहोस्"):
        st.session_state.menu = edited.dropna(subset=["Item"]).copy()
        st.success("Menu save भयो ✅")
        st.rerun()

st.caption("Restaurant POS - Binod · Lesson 200 🎉 — Reservation + Waitlist")
backup_buffer = io.BytesIO()
with pd.ExcelWriter(backup_buffer, engine="openpyxl") as writer:
    st.session_state.menu.to_excel(writer, sheet_name="Menu", index=False)
    pd.DataFrame(st.session_state.orders).to_excel(writer, sheet_name="Orders", index=False)
    pd.DataFrame(st.session_state.sales).to_excel(writer, sheet_name="Sales", index=False)
    st.session_state.inventory.to_excel(writer, sheet_name="Inventory", index=False)
st.download_button("💾 Backup Excel download", backup_buffer.getvalue(), file_name="pos-backup.xlsx")
restore_file = st.file_uploader("♻️ Backup बाट Menu restore", type=["xlsx"], key="restore_backup")
if restore_file and st.button("Menu restore गर्नुहोस्"):
    try:
        restored_menu = pd.read_excel(restore_file, sheet_name="Menu")
        st.session_state.menu = restored_menu.dropna(subset=["Item"]).copy()
        st.success("Menu restore भयो ✅")
        st.rerun()
    except Exception:
        st.error("File मिलेन, Backup Excel नै हाल्नुहोस्।")
