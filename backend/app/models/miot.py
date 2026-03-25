from pydantic import BaseModel


class MiotValueRange(BaseModel):
    min: int | float
    max: int | float
    step: int | float


class MiotEnumValue(BaseModel):
    value: int
    description: str


class MiotProperty(BaseModel):
    iid: int
    description: str = ""
    format: str = ""
    access: list[str] = []
    value_range: MiotValueRange | None = None
    value_list: list[MiotEnumValue] | None = None
    unit: str = ""


class MiotAction(BaseModel):
    iid: int
    description: str = ""
    in_params: list[dict] = []
    out_params: list[dict] = []


class MiotService(BaseModel):
    iid: int
    type: str = ""
    description: str = ""
    properties: list[MiotProperty] = []
    actions: list[MiotAction] = []


class DeviceSpec(BaseModel):
    type: str = ""
    description: str = ""
    services: list[MiotService] = []
