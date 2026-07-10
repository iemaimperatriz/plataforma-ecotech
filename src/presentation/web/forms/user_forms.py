from flask_wtf import FlaskForm
from wtforms import HiddenField, IntegerField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional


class DisposalForm(FlaskForm):
    item_id = SelectField("Item descartado", coerce=int, validators=[DataRequired()])
    collection_point_id = SelectField(
        "Ponto de descarte",
        coerce=int,
        validators=[DataRequired()],
    )
    quantity = IntegerField("Quantidade", validators=[DataRequired(), NumberRange(min=1)])
    user_latitude = HiddenField("Latitude do usuário", validators=[Optional()])
    user_longitude = HiddenField("Longitude do usuário", validators=[Optional()])
    fallback_location = StringField("Localização manual (bairro, CEP ou endereço)")
    submit = SubmitField("Registrar descarte")


class UserProfileForm(FlaskForm):
    name = StringField("Nome", validators=[DataRequired()])
    submit = SubmitField("Salvar dados")
