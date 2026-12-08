"""VoiceCalc AI keypad."""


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
    if key == "%":
        return expression + "%"
    return expression + {"×":"*","÷":"/","−":"-"}.get(key,key)


def append_to_state(key: str):
    import streamlit as st
    st.session_state.calc_expression = apply_key(st.session_state.get("calc_expression",""), key)
    st.session_state.expression = st.session_state.calc_expression


def render_keyboard(on_equal=None):
    import streamlit as st
    rows=[["7","8","9","÷","%","√","x²"],["4","5","6","×","π","e","xʸ"],["1","2","3","−","±","1/x","( )"],["0",".","+","=","DEL","AC",""]]
    for row_index,row in enumerate(rows):
        cols=st.columns(7,gap="small")
        for col,key in zip(cols,row):
            if not key:
                continue
            if key == "=":
                col.button("=",key=f"key_equal_{row_index}",type="primary",use_container_width=True,on_click=on_equal)
            else:
                col.button(key,key=f"key_{row_index}_{key}",use_container_width=True,on_click=append_to_state,args=(key,),type="primary" if key in {"÷","×","−","+","%","√","x²"} else "secondary")
