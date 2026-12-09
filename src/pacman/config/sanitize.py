"""Turn a raw config dict into a Data object."""

from pydantic import ValidationError

from src.pacman.config.models import Data


def build_data(raw: object) -> Data:
    """Build Data; each invalid key is reported and replaced by its default."""
    if not isinstance(raw, dict):
        print("Error: the config must be a JSON object, using defaults")
        return Data()
    values = dict(raw)
    for _ in range(len(Data.model_fields) + 1):
        try:
            return Data(**values)
        except ValidationError as err:
            for problem in err.errors():
                key = problem["loc"][0] if problem["loc"] else None
                print(
                    f"Error: invalid '{key}' ({problem['msg']}), "
                    "using the default value"
                )
                values.pop(str(key), None)
    return Data()
