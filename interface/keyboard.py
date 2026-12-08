"""Accessible calculator keypad and state-safe expression editing."""


def apply_key(expression: str, key: str) -> str:
    if key in ("AC", "C"):
        return ""
    if key == "DEL":
        return expression[:-1]
    if key == "( )":
        return expression + ("(" if expression.count("(") <= expression.count(")") else ")")
    if key == "π":
        return expression + "pi"
    if key == "e":
        return expression + "e"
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
    if key == "%":
        return expression + "%"
    if key == "=":
        return expression
    return expression + {"×": "*", "÷": "/", "−": "-"}.get(key, key)


def append_to_state(key: str):
    import streamlit as st
    old = st.session_state.get("calc_expression", "")
    st.session_state.setdefault("undo_stack", []).append(old)
    st.session_state.calc_expression = apply_key(old, key)
    st.session_state.expression = st.session_state.calc_expression
    st.session_state.error = ""


def render_keyboard(on_equal=None):
    """Render the four-column keypad; equals calls the real calculation callback."""
    import streamlit as st
    rows = [
        ["7", "8", "9", "÷"],
        ["4", "5", "6", "×"],
        ["1", "2", "3", "−"],
        ["0", ".", "( )", "+"],
        ["%", "√", "x²", "xʸ"],
        ["π", "e", "DEL", "AC"],
    ]
    for row_index, row in enumerate(rows):
        cols = st.columns(4, gap="small")
        for col, key in zip(cols, row):
            operator = key in {"÷", "×", "−", "+", "%", "√", "x²", "xʸ"}
            col.button(
                key, key=f"key_{row_index}_{key}", use_container_width=True,
                type="primary" if operator else "secondary",
                on_click=append_to_state, args=(key,),
            )
    if on_equal:
        st.button("=  Calculer", key="key_equals", type="primary", use_container_width=True, on_click=on_equal)
