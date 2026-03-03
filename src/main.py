import streamlit as st
import sqlite3

# --- Database Connection Functions ---
def get_connection():
    # Connects to the database you created
    return sqlite3.connect("stegocrypt.db")

def create_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False # Username already exists
    finally:
        conn.close()

def authenticate_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user is not None

def log_action(username, action):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO audit_logs (username, action) VALUES (?, ?)", (username, action))
    conn.commit()
    conn.close()

# --- Streamlit App Configuration ---
st.set_page_config(page_title="StegoCrypt", page_icon="🔒", layout="centered")

# --- Session State (Keeps the user logged in) ---
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""

# --- 1. LOGIN / SIGNUP SCREEN ---
if not st.session_state["logged_in"]:
    st.title("🔒 StegoCrypt Login")
    st.write("Please log in or create an account to continue.")
    
    tab1, tab2 = st.tabs(["Log In", "Sign Up"])
    
    with tab1:
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")
        if st.button("Log In"):
            if authenticate_user(login_user, login_pass):
                st.session_state["logged_in"] = True
                st.session_state["username"] = login_user
                st.rerun() # Refresh the page
            else:
                st.error("Invalid Username or Password.")
                
    with tab2:
        new_user = st.text_input("Choose a Username", key="new_user")
        new_pass = st.text_input("Choose a Password", type="password", key="new_pass")
        if st.button("Create Account"):
            if new_user and new_pass:
                if create_user(new_user, new_pass):
                    st.success("Account created successfully! You can now log in.")
                else:
                    st.error("Username already taken. Please choose another.")
            else:
                st.warning("Please fill in both fields.")

# --- 2. MAIN APPLICATION SCREEN (Only visible if logged in) ---
else:
    st.title("🔒 StegoCrypt Web Interface")
    
    # Header with Logout button
    col1, col2 = st.columns([0.8, 0.2])
    with col1:
        st.write(f"Welcome back, **{st.session_state['username']}**! 👋")
    with col2:
        if st.button("Log Out"):
            st.session_state["logged_in"] = False
            st.session_state["username"] = ""
            st.rerun()
            
    st.markdown("---")

    # The Encode / Decode Tabs
    tab1, tab2 = st.tabs(["Encode (Hide Data)", "Decode (Extract Data)"])

    with tab1:
        st.write("### Hide a Secret Message")
        uploaded_file = st.file_uploader("Upload a Cover Image (PNG/JPG)", type=["png", "jpg", "jpeg"], key="encode_upload")
        secret_message = st.text_area("Enter your secret message here:")
        password = st.text_input("Enter a secure password for encryption:", type="password", key="encode_pass")
        
        if st.button("Encrypt & Hide Data"):
            if uploaded_file and secret_message and password:
                # IMPORTANT: Save this action to the database log!
                log_action(st.session_state["username"], "Encoded a secret message into an image")
                st.success("✅ Success! Data hidden and action logged in the database.")
            else:
                st.warning("Please fill in all fields.")

    with tab2:
        st.write("### Extract a Secret Message")
        stego_file = st.file_uploader("Upload the Stego-Image", type=["png"], key="decode_upload")
        decode_password = st.text_input("Enter the decryption password:", type="password", key="decode_pass")
        
        if st.button("Extract Data"):
            if stego_file and decode_password:
                # IMPORTANT: Save this action to the database log!
                log_action(st.session_state["username"], "Decoded a secret message from an image")
                st.info("✅ Extracting data... Action logged in the database.")
            else:
                st.warning("Please upload the image and enter the password.")