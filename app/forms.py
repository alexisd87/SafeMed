"""Formularios con validación del lado del servidor y token CSRF (Flask-WTF)."""
from flask_wtf import FlaskForm
from wtforms import DateTimeLocalField, EmailField, PasswordField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp, ValidationError

PASSWORD_RULES = [
    DataRequired(),
    Length(min=12, max=128, message="La contraseña debe tener entre 12 y 128 caracteres."),
    Regexp(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).+$",
           message="Debe incluir mayúsculas, minúsculas y números."),
]


class LoginForm(FlaskForm):
    email = EmailField("Correo", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Contraseña", validators=[DataRequired(), Length(max=128)])


class RegisterForm(FlaskForm):
    # Sin campo "role": el servidor asigna "patient" (amenaza E2)
    full_name = StringField("Nombre completo", validators=[
        DataRequired(), Length(min=3, max=80),
        Regexp(r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü .'-]+$", message="Solo letras y espacios.")])
    email = EmailField("Correo", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Contraseña", validators=PASSWORD_RULES)
    confirm = PasswordField("Confirmar contraseña",
                            validators=[DataRequired(), EqualTo("password", "Las contraseñas no coinciden.")])


class AppointmentForm(FlaskForm):
    doctor_id = SelectField("Médico", coerce=int, validators=[DataRequired()])
    scheduled_for = DateTimeLocalField("Fecha y hora", format="%Y-%m-%dT%H:%M", validators=[DataRequired()])
    reason = StringField("Motivo", validators=[DataRequired(), Length(min=3, max=200)])


class NoteForm(FlaskForm):
    content = TextAreaField("Nota clínica", validators=[DataRequired(), Length(min=3, max=5000)])


class EmptyForm(FlaskForm):
    """Solo lleva el token CSRF (cancelar, cerrar sesión, activar/desactivar)."""


class CreateStaffForm(FlaskForm):
    full_name = StringField("Nombre completo", validators=[DataRequired(), Length(min=3, max=80)])
    email = EmailField("Correo", validators=[DataRequired(), Email(), Length(max=120)])
    role = SelectField("Rol", choices=[("doctor", "Médico"), ("admin", "Administrador")])
    password = PasswordField("Contraseña temporal", validators=PASSWORD_RULES)

    def validate_role(self, field):
        if field.data not in ("doctor", "admin"):
            raise ValidationError("Rol no válido.")
