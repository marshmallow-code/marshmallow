import pytest

from marshmallow import Schema, ValidationError, fields, pre_load


def test_pre_load_error_in_many_load_only_invalidates_offending_item():
    class UserSchema(Schema):
        name = fields.Str()
        age = fields.Int()
        height = fields.Float()

        @pre_load(pass_collection=False)
        def check_age(self, data, **kwargs):
            if data["age"] < 18:
                raise ValidationError("Minor user", "age")
            return data

    data = [
        {"name": "dk", "age": 20, "height": "5.5"},
        {"name": "dd", "age": 19, "height": "5.5"},
        {"name": "df", "age": 10, "height": "5.5"},
    ]

    schema = UserSchema()
    with pytest.raises(ValidationError) as excinfo:
        schema.load(data, many=True)

    err = excinfo.value
    # The error is attached to the offending item's index.
    assert 2 in err.messages
    assert "Minor user" in str(err.messages[2])

    # The remaining items are still deserialized and returned as valid data.
    valid_items = [item for item in err.valid_data if item]
    assert [item["name"] for item in valid_items] == ["dk", "dd"]
    assert [item["age"] for item in valid_items] == [20, 19]
    assert [item["height"] for item in valid_items] == [5.5, 5.5]
