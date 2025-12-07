# Task: Improve API Key UI in Sidebar

The user finds the current API Key input UI unclear. We need to add instructions and visual feedback so the user knows to press Enter to save the key.

## Context
* **File:** `streamlit_multipage_app/streamlit_app.py`

## Job: Update Sidebar Logic

**Edit `streamlit_multipage_app/streamlit_app.py`:**

1.  **Locate** the Global API Key input section at the top of the sidebar.
2.  **Modify** the `st.text_input` and surrounding logic to:
    * **Update Label:** Change the label to `"🔑 DeepSeek API Key (Press Enter to Save)"`.
    * **Add Success Feedback:** Immediately after the input, check if the key is currently saved in `st.session_state`.
        * If it is, display a success message: `st.success("API Key ready! ✅")`.
    * **Add Placeholder:** Use `"Paste key and press Enter"` to guide the user.

**Target Code Structure:**
```python
st.sidebar.title("Settings")

# API Key Input with clearer instructions
api_key_input = st.sidebar.text_input(
    "🔑 DeepSeek API Key (Press Enter to Save)",
    type="password",
    placeholder="Paste key and press Enter",
    help="Get your key from DeepSeek Platform. Press Enter to apply."
)

# Logic to save and show feedback
if api_key_input:
    st.session_state['global_deepseek_key'] = api_key_input
    st.sidebar.success("API Key ready! ✅")
    