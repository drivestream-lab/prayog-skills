from app.routes import submit_name


def test_submit_name():
    assert submit_name("a") == {"name": "a"}
