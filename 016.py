from pydantic import BaseModel, ValidationError


class Input(BaseModel):
    count: int


try:
    Input(count="不是数字")
except ValidationError as exc:
    errors = exc.errors(
        include_input=False,
        include_context=False,
        include_url=False,
    )

    for error in errors:
        print({
            "field": error["loc"],
            "type": error["type"],
        })