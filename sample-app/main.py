from __future__ import annotations as _annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastui import AnyComponent, FastUI, prebuilt_html
from fastui import components as c
from fastui.components.display import DisplayLookup
from fastui.events import BackEvent, GoToEvent
from fastui.forms import fastui_form
from pydantic import BaseModel, Field

app = FastAPI()


# ---- sample data ----------------------------------------------------------


class Employee(BaseModel):
    id: int = Field(title='ID')
    name: str = Field(title='Name')
    role: str = Field(title='Role')
    department: str = Field(title='Department')
    email: str = Field(title='Email')


employees: list[Employee] = [
    Employee(id=1, name='Asha Rao', role='Backend Engineer', department='Engineering', email='asha@example.com'),
    Employee(id=2, name='Liam Chen', role='Frontend Engineer', department='Engineering', email='liam@example.com'),
    Employee(id=3, name='Priya Nair', role='Product Manager', department='Product', email='priya@example.com'),
    Employee(id=4, name='Diego Alvarez', role='Designer', department='Design', email='diego@example.com'),
    Employee(id=5, name='Sara Kim', role='Data Analyst', department='Data', email='sara@example.com'),
]

employees_by_id = {e.id: e for e in employees}


# ---- shared page shell ------------------------------------------------------


def page(*components: AnyComponent, title: str | None = None) -> list[AnyComponent]:
    return [
        c.PageTitle(text=f'FastUI Sample — {title}' if title else 'FastUI Sample'),
        c.Navbar(
            title='FastUI Sample',
            title_event=GoToEvent(url='/'),
            start_links=[
                c.Link(
                    components=[c.Text(text='Employees')],
                    on_click=GoToEvent(url='/'),
                    active='startswith:/employees',
                ),
                c.Link(
                    components=[c.Text(text='Login')],
                    on_click=GoToEvent(url='/login'),
                    active='startswith:/login',
                ),
            ],
        ),
        c.Page(
            components=[
                *((c.Heading(text=title),) if title else ()),
                *components,
            ],
        ),
        c.Footer(extra_text='FastUI sample app', links=[]),
    ]


# ---- routes: employee table + detail --------------------------------------


@app.get('/api/', response_model=FastUI, response_model_exclude_none=True)
def employees_table() -> list[AnyComponent]:
    return page(
        c.Table(
            data=employees,
            columns=[
                DisplayLookup(field='name', on_click=GoToEvent(url='/employees/{id}')),
                DisplayLookup(field='role'),
                DisplayLookup(field='department'),
                DisplayLookup(field='email'),
            ],
        ),
        title='Employees',
    )


@app.get('/api/employees/{employee_id}', response_model=FastUI, response_model_exclude_none=True)
def employee_detail(employee_id: int) -> list[AnyComponent]:
    employee = employees_by_id.get(employee_id)
    if employee is None:
        return page(c.Text(text='Employee not found'), title='Not Found')
    return page(
        c.Link(components=[c.Text(text='Back')], on_click=BackEvent()),
        c.Details(
            data=employee,
            fields=[
                DisplayLookup(field='name'),
                DisplayLookup(field='role'),
                DisplayLookup(field='department'),
                DisplayLookup(field='email'),
            ],
        ),
        title=employee.name,
    )


# ---- routes: illustrative login form ---------------------------------------


class LoginForm(BaseModel):
    email: str = Field(title='Email', json_schema_extra={'autocomplete': 'email'})
    password: str = Field(title='Password', json_schema_extra={'autocomplete': 'current-password'}, min_length=1)


@app.get('/api/login', response_model=FastUI, response_model_exclude_none=True)
def login_form_page() -> list[AnyComponent]:
    return page(
        c.ModelForm(model=LoginForm, submit_url='/api/login'),
        title='Login',
    )


@app.post('/api/login', response_model=FastUI, response_model_exclude_none=True)
def login_submit(form: LoginForm = fastui_form(LoginForm)) -> list[AnyComponent]:
    # Sample-only: accepts anything and just echoes it back.
    # Swap this block for real authentication logic when you're ready.
    return page(
        c.Text(text=f'Received login attempt for {form.email} (sample only — no real auth is performed).'),
        title='Login',
    )


# ---- prebuilt frontend ------------------------------------------------------


@app.get('/{path:path}')
async def html_landing() -> HTMLResponse:
    return HTMLResponse(prebuilt_html(title='FastUI Sample'))
