from interface.keyboard import apply_key

def test_key_insertions_and_operators():
    assert apply_key("", "7") == "7"
    assert apply_key("2", "×") == "2*"
    assert apply_key("1", "÷") == "1/"
    assert apply_key("4", "+") == "4+"
    assert apply_key("5", "−") == "5-"

def test_delete_clear_and_parentheses():
    assert apply_key("123", "DEL") == "12"
    assert apply_key("123", "AC") == ""
    assert apply_key("", "( )") == "("
    assert apply_key("(1+2", "( )") == "(1+2)"
    assert apply_key("5", "C") == ""

def test_scientific_keys_and_equal():
    assert apply_key("", "π") == "pi"
    assert apply_key("", "√") == "sqrt("
    assert apply_key("3", "x²") == "3**2"
    assert apply_key("2", "xʸ") == "2**"
    assert apply_key("5", "%") == "5%"
    assert apply_key("5", "=") == "5"
