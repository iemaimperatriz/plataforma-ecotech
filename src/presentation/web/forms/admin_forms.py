from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    BooleanField,
    FloatField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import DataRequired, Email, NumberRange, Optional


class ItemForm(FlaskForm):
    name = StringField("Nome do item", validators=[DataRequired()])
    points = IntegerField(
        "Pontos por descarte",
        validators=[DataRequired(), NumberRange(min=1)],
    )
    environmental_impact = FloatField(
        "Impacto ambiental por descarte (kg CO2 evitado)",
        validators=[Optional(), NumberRange(min=0.01)],
    )
    image = FileField(
        "Imagem do item",
        validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Formatos aceitos: JPG, PNG ou WEBP")],
    )
    is_active = BooleanField("Ativo", default=True)
    submit = SubmitField("Salvar item")


class CollectionPointForm(FlaskForm):
    name = StringField("Nome do ponto", validators=[DataRequired()])
    address = StringField("Endereço", validators=[DataRequired()])
    latitude = FloatField("Latitude", validators=[DataRequired()])
    longitude = FloatField("Longitude", validators=[DataRequired()])
    is_active = BooleanField("Ativo", default=True)
    submit = SubmitField("Salvar ponto")


class CompanyForm(FlaskForm):
    name = StringField("Nome da empresa", validators=[DataRequired()])
    description = StringField("Descrição", validators=[Optional()])
    website = StringField("Website", validators=[Optional()])
    contact = StringField("Contato", validators=[Optional()])
    is_active = BooleanField("Ativa", default=True)
    submit = SubmitField("Salvar empresa")


class RewardForm(FlaskForm):
    company_id = SelectField("Empresa", coerce=int, validators=[DataRequired()])
    name = StringField("Nome do produto ou cupom", validators=[DataRequired()])
    description = StringField("Descrição", validators=[Optional()])
    reward_type = SelectField(
        "Tipo",
        choices=[("product", "Produto"), ("coupon", "Cupom de desconto")],
        validators=[DataRequired()],
    )
    points_cost = IntegerField("Pontos necessários", validators=[DataRequired(), NumberRange(min=1)])
    coupon_code = StringField("Código do cupom", validators=[Optional()])
    is_active = BooleanField("Ativo", default=True)
    submit = SubmitField("Salvar recompensa")


class UserCreateForm(FlaskForm):
    name = StringField("Nome", validators=[DataRequired()])
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    role = SelectField(
        "Perfil",
        choices=[("user", "Usuário"), ("admin", "Administrador"), ("company", "Empresa")],
        validators=[DataRequired()],
    )
    company_id = SelectField("Empresa vinculada", coerce=int, validators=[Optional()], default=0)
    password = PasswordField("Senha", validators=[DataRequired()])
    is_active_account = BooleanField("Ativo", default=True)
    submit = SubmitField("Cadastrar usuário")


class UserUpdateForm(FlaskForm):
    name = StringField("Nome", validators=[DataRequired()])
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    role = SelectField(
        "Perfil",
        choices=[("user", "Usuário"), ("admin", "Administrador"), ("company", "Empresa")],
        validators=[DataRequired()],
    )
    company_id = SelectField("Empresa vinculada", coerce=int, validators=[Optional()], default=0)
    password = PasswordField("Nova senha (opcional)", validators=[Optional()])
    is_active_account = BooleanField("Ativo", default=True)
    submit = SubmitField("Salvar alterações")
