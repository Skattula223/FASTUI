from fastapi.testclient import TestClient

from main import app, employees

client = TestClient(app)


def test_employees_table():
    r = client.get('/api/')
    assert r.status_code == 200
    body = r.text
    for employee in employees:
        assert employee.name in body


def test_employee_detail_found():
    r = client.get('/api/employees/2')
    assert r.status_code == 200
    assert 'Liam Chen' in r.text


def test_employee_detail_not_found():
    r = client.get('/api/employees/999')
    assert r.status_code == 200
    assert 'Employee not found' in r.text


def test_login_form_page():
    r = client.get('/api/login')
    assert r.status_code == 200
    assert 'Login' in r.text


def test_login_submit():
    r = client.post('/api/login', data={'email': 'test@example.com', 'password': 'secret'})
    assert r.status_code == 200
    assert 'test@example.com' in r.text


def test_html_landing():
    r = client.get('/')
    assert r.status_code == 200
    assert 'FastUI Sample' in r.text
