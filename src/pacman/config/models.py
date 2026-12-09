from pydantic import BaseModel, Field


class Level(BaseModel):
    # values greater than 0
    width: int = Field(gt=0)
    height: int = Field(gt=0)


def _default_levels() -> list[Level]:
    sizes = [
        (28, 18),
        (28, 31),
        (32, 35),
        (30, 20),
        (30, 24),
        (32, 26),
        (32, 30),
        (34, 32),
        (34, 34),
        (36, 36),
    ]
    return [Level(width=w, height=h) for w, h in sizes]


class Data(BaseModel):
    highscore_filename: str = "highscores.json"
    lives: int = Field(default=3, gt=0)
    pacgum: int = Field(default=42, gt=0)
    points_per_pacgum: int = Field(default=10, ge=0)
    points_per_super_pacgum: int = Field(default=50, ge=0)
    points_per_ghost: int = Field(default=200, ge=0)
    seed: int = Field(default=42, gt=0)
    level_max_time: int = Field(default=90, ge=0)
    levels: list[Level] = Field(default_factory=_default_levels, min_length=1)
