"""State-safe helpers for calculator keyboard keys."""

def apply_key(expression: str, key: str) -> str:
    if key == "AC": return ""
    if key == "C": return ""
    if key == "DEL": return expression[:-1]
    if key == "( )":
        return expression + ("(" if expression.count("(") <= expression.count(")") else ")")
    if key == "π": return expression + "pi"
    if key == "√": return expression + "sqrt("
    if key == "x²": return expression + "**2"
    if key == "xʸ": return expression + "**"
    if key == "1/x": return f"1/({expression})" if expression else "1/("
    if key == "±":
        return f"-({expression})" if expression and not expression.startswith("-(") else expression[2:-1] if expression.startswith("-(") and expression.endswith(")") else "-"
    if key == "=": return expression
    return expression + {"×":"*", "÷":"/", "−":"-"}.get(key, key)


def append_to_state(key: str):
    import streamlit as st
    st.session_state.expression = apply_key(st.session_state.get("expression", ""), key)
    st.session_state.calc_expression = st.session_state.expression


def render_keyboard():
    """Render functional calculator keypad; callbacks preserve state across reruns."""
    import streamlit as st
    rows = [["AC", "C", "DEL", "÷"], ["7", "8", "9", "×"], ["4", "5", "6", "−"],
            ["1", "2", "3", "+"], ["0", ".", "( )", "="], ["%", "√", "x²", "xʸ"],
            ["π", "±", "1/x"]]
    for row in rows:
        cols = st.columns(len(row))
        for col, key in zip(cols, row):
            if key == "=":
                col.button(key, key=f"key_{key}", type="primary", use_container_width=True, on_click=st.session_state.get("run_calculation"))
            else:
                col.button(key, key=f"key_{key}", use_container_width=True, on_click=append_to_state, args=(key,))
