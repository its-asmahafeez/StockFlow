
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange


# =====================================================
# ADD PRODUCT FORM
# =====================================================

class addproduct(FlaskForm):

    prodname = StringField(
        'Product Name',
        validators=[DataRequired()]
    )

    prodqty = IntegerField(
        'Quantity',
        validators=[
            DataRequired(),
            NumberRange(min=5, max=1000000)
        ]
    )

    prodsubmit = SubmitField('Save Changes')


# =====================================================
# EDIT PRODUCT FORM
# =====================================================

class editproduct(FlaskForm):

    editname = StringField(
        'Product Name',
        validators=[DataRequired()]
    )

    editqty = IntegerField(
        'Quantity',
        validators=[
            DataRequired(),
            NumberRange(min=5, max=1000000)
        ]
    )

    editsubmit = SubmitField('Save Changes')


# =====================================================
# ADD LOCATION FORM
# =====================================================

class addlocation(FlaskForm):

    locname = StringField(
        'Location Name',
        validators=[DataRequired()]
    )

    locsubmit = SubmitField('Save Changes')


# =====================================================
# EDIT LOCATION FORM
# =====================================================

class editlocation(FlaskForm):

    editlocname = StringField(
        'Location Name',
        validators=[DataRequired()]
    )

    editlocsubmit = SubmitField('Save Changes')


# =====================================================
# MOVE PRODUCT / TRANSFER FORM
# =====================================================

class moveproduct(FlaskForm):

    mprodname = SelectField(
        'Product Name',
        choices=[],
        validators=[DataRequired()]
    )

    src = SelectField(
        'Source',
        choices=[],
        validators=[DataRequired()]
    )

    destination = SelectField(
        'Destination',
        choices=[],
        validators=[DataRequired()]
    )

    mprodqty = IntegerField(
        'Quantity',
        validators=[
            DataRequired(),
            NumberRange(min=5, max=1000000)
        ]
    )

    movesubmit = SubmitField('Move')
