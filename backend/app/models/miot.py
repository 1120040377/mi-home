from pydantic import BaseModel


class MiotValueRange(BaseModel):
    min: int | float
    max: int | float
    step: int | float


class MiotEnumValue(BaseModel):
    value: int
    description: str
    description_en: str = ""


class MiotProperty(BaseModel):
    iid: int
    description: str = ""
    description_en: str = ""
    format: str = ""
    access: list[str] = []
    value_range: MiotValueRange | None = None
    value_list: list[MiotEnumValue] | None = None
    unit: str = ""


class MiotAction(BaseModel):
    iid: int
    description: str = ""
    description_en: str = ""
    in_params: list = []
    out_params: list = []


class MiotService(BaseModel):
    iid: int
    type: str = ""
    description: str = ""
    description_en: str = ""
    properties: list[MiotProperty] = []
    actions: list[MiotAction] = []


class DeviceSpec(BaseModel):
    type: str = ""
    description: str = ""
    description_en: str = ""
    services: list[MiotService] = []
