"""Functional compact keypad with Streamlit state callbacks."""


def apply_key(expression: str, key: str) -> str:
    if key in ("AC", "C"):
        return ""
    if key == "DEL":
        return expression[:-1]
    if key == "( )":
        return expression + ("(" if expression.count("(") <= expression.count(")") else ")")
    if key == "π":
        return expression + "pi"
    if key == "√":
        return expression + "sqrt("
    if key == "x²":
        return expression + "**2"
    if key == "xʸ":
        return expression + "**"
    if key == "1/x":
        return f"1/({expression})" if expression else "1/("
    if key == "±":
        if expression.startswith("-(") and expression.endswith(")"):
            return expression[2:-1]
        return f"-({expression})" if expression else "-"
    if key == "=":
        return expression
    return expression + {"×": "*", "÷": "/", "−": "-"}.get(key, key)


def append_to_state(key: str):
    import streamlit as st
    expression = st.session_state.get("calc_expression", "")
    st.session_state.calc_expression = apply_key(expression, key)
    st.session_state.expression = st.session_state.calc_expression


def render_keyboard():
    """Render the number/operator grid shown in the reference image."""
    import streamlit as st
    rows = [
        ["7", "8", "9", "÷", "%", "√", "x²"],
        ["4", "5", "6", "×", "π", "e", "xʸ"],
        ["1", "2", "3", "−", "±", "1/x", "( )"],
        ["0", ".", "+", "=", "DEL", "AC"],
    ]
    for row_index, row in enumerate(rows):
        columns = st.columns(7 if len(row) == 7 else 7, gap="small")
        if len(row) == 6:
            row = row + [""]
        for col, key in zip(columns, row):
            if not key:
                continue
            if key == "=":
                col.button(key, key="key_equals", type="primary", use_container_width=True, on_click=st.session_state.get("run_calculation"))
            else:
                col.button(key, key=f"key_{row_index}_{key}", use_container_width=True, on_click=append_to_state, args=(key,))
