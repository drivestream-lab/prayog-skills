from app.routes import submit_name


def test_accepts_a_name():
    assert submit_name("a") == {"name": "a"}


def test_refuses_a_name_with_its_reason():
    assert submit_name("")["error"]["reason"] == "empty"


def test_records_the_refusal():
    from app.refusals import refusals
    submit_name("")
    assert refusals() == 1
