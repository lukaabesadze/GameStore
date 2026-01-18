
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import  FileField, SubmitField
from wtforms.validators import DataRequired
from wtforms import StringField, TextAreaField
from wtforms.validators import  Length





class DeviceForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    description = TextAreaField("Description", validators=[DataRequired()])
    image = FileField(
        "Image",
        validators=[FileAllowed(["jpg", "png", "jpeg", "webp"])]
    )
    submit = SubmitField("Save")



class CommentForm(FlaskForm):
    username = StringField(
        "სახელი",
        validators=[DataRequired(), Length(min=2, max=50)]
    )
    text = TextAreaField(
        "კომენტარი",
        validators=[DataRequired(), Length(min=3)]
    )
    submit = SubmitField("დაკომენტარება")

