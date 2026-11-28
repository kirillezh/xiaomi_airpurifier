"""Constants for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from homeassistant.const import Platform

DOMAIN = "xiaomi_miio_airpurifier_y"

CONF_MODEL = "model"
CONF_RETRIES = "retries"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_FIRMWARE_VERSION = "firmware_version"
CONF_HARDWARE_VERSION = "hardware_version"

DEFAULT_NAME = "Xiaomi Miio Device"
DEFAULT_RETRIES = 20
DEFAULT_SCAN_INTERVAL = 10

HUMIDIFIER_MODELS = (
    "zhimi.humidifier.v1",
    "zhimi.humidifier.ca1",
    "zhimi.humidifier.ca4",
    "zhimi.humidifier.cb1",
    "zhimi.humidifier.cb2",
    "deerma.humidifier.mjjsq",
    "deerma.humidifier.jsq",
    "deerma.humidifier.jsq1",
    "deerma.humidifier.jsq2w",
    "deerma.humidifier.jsq3",
    "deerma.humidifier.jsq5",
    "deerma.humidifier.jsqs",
    "shuii.humidifier.jsq001",
)

DEHUMIDIFIER_MODELS = ("nwt.derh.wdh318efw1",)

FAN_MODELS = (
    "zhimi.airpurifier.v1",
    "zhimi.airpurifier.v2",
    "zhimi.airpurifier.v3",
    "zhimi.airpurifier.v5",
    "zhimi.airpurifier.v6",
    "zhimi.airpurifier.v7",
    "zhimi.airpurifier.m1",
    "zhimi.airpurifier.m2",
    "zhimi.airpurifier.ma1",
    "zhimi.airpurifier.ma2",
    "zhimi.airpurifier.sa1",
    "zhimi.airpurifier.sa2",
    "zhimi.airpurifier.mc1",
    "zhimi.airpurifier.mc2",
    "zhimi.airpurifier.ma4",
    "zhimi.airpurifier.mb3",
    "zhimi.airpurifier.za1",
    "zhimi.airp.vb4",
    "zhimi.airp.rmb1",
    "airdog.airpurifier.x3",
    "airdog.airpurifier.x5",
    "airdog.airpurifier.x7sm",
    "dmaker.airfresh.a1",
    "zhimi.airfresh.va2",
    "zhimi.airfresh.va4",
    "dmaker.airfresh.t2017",
    "zhimi.fan.v2",
    "zhimi.fan.v3",
    "zhimi.fan.sa1",
    "zhimi.fan.za1",
    "zhimi.fan.za3",
    "zhimi.fan.za4",
    "dmaker.fan.p5",
    "dmaker.fan.p8",
    "dmaker.fan.p9",
    "dmaker.fan.p10",
    "dmaker.fan.p11",
    "dmaker.fan.p18",
    "leshow.fan.ss4",
    "dmaker.fan.1c",
)

MODEL_NAMES: dict[str, str] = {
    "zhimi.airpurifier.v1": "Xiaomi Air Purifier",
    "zhimi.airpurifier.v2": "Xiaomi Air Purifier 2",
    "zhimi.airpurifier.v3": "Xiaomi Air Purifier V3",
    "zhimi.airpurifier.v5": "Xiaomi Air Purifier V5",
    "zhimi.airpurifier.v6": "Xiaomi Air Purifier Pro",
    "zhimi.airpurifier.v7": "Xiaomi Air Purifier Pro V7",
    "zhimi.airpurifier.m1": "Xiaomi Air Purifier 2 Mini",
    "zhimi.airpurifier.m2": "Xiaomi Air Purifier Mini",
    "zhimi.airpurifier.ma1": "Xiaomi Air Purifier MA1",
    "zhimi.airpurifier.ma2": "Xiaomi Air Purifier MA2",
    "zhimi.airpurifier.sa1": "Xiaomi Air Purifier Super",
    "zhimi.airpurifier.sa2": "Xiaomi Air Purifier Super 2",
    "zhimi.airpurifier.mc1": "Xiaomi Air Purifier 2S",
    "zhimi.airpurifier.mc2": "Xiaomi Air Purifier 2H",
    "zhimi.airpurifier.ma4": "Xiaomi Air Purifier 3",
    "zhimi.airpurifier.mb3": "Xiaomi Air Purifier 3H",
    "zhimi.airpurifier.za1": "Xiaomi Air Purifier ZA1",
    "zhimi.airp.vb4": "Xiaomi Air Purifier 4 Pro",
    "zhimi.airp.rmb1": "Xiaomi Air Purifier 4 Lite",
    "airdog.airpurifier.x3": "AirDog X3",
    "airdog.airpurifier.x5": "AirDog X5",
    "airdog.airpurifier.x7sm": "AirDog X7SM",
    "zhimi.humidifier.v1": "Xiaomi Air Humidifier",
    "zhimi.humidifier.ca1": "Smartmi Evaporative Humidifier CA1",
    "zhimi.humidifier.ca4": "Smartmi Evaporative Humidifier 2",
    "zhimi.humidifier.cb1": "Smartmi Evaporative Humidifier CB1",
    "zhimi.humidifier.cb2": "Smartmi Evaporative Humidifier CB2",
    "deerma.humidifier.mjjsq": "Mijia Smart Sterilization Humidifier S",
    "deerma.humidifier.jsq": "Mijia Intelligent Sterilization Humidifier",
    "deerma.humidifier.jsq1": "Mijia Intelligent Sterilization Humidifier SCK0A45",
    "deerma.humidifier.jsq2w": "Mijia Smart Humidifier 2",
    "deerma.humidifier.jsq3": "Mijia Humidifier 4L",
    "deerma.humidifier.jsq5": "Mijia Intelligent Sterilization Humidifier",
    "deerma.humidifier.jsqs": "Mijia Smart Sterilization Humidifier S",
    "shuii.humidifier.jsq001": "Zero Fog Humidifier",
    "nwt.derh.wdh318efw1": "New Widetech Internet Dehumidifier",
    "zhimi.airfresh.va2": "Smartmi Fresh Air System VA2",
    "zhimi.airfresh.va4": "Smartmi Fresh Air System VA4",
    "dmaker.airfresh.t2017": "Mi Fresh Air Ventilator T2017",
    "dmaker.airfresh.a1": "Mi Fresh Air Ventilator A1",
    "zhimi.fan.v2": "Xiaomi Pedestal Fan V2",
    "zhimi.fan.v3": "Xiaomi Pedestal Fan V3",
    "zhimi.fan.sa1": "Xiaomi Pedestal Fan SA1",
    "zhimi.fan.za1": "Xiaomi Pedestal Fan ZA1",
    "zhimi.fan.za3": "Xiaomi Pedestal Fan ZA3",
    "zhimi.fan.za4": "Xiaomi Pedestal Fan ZA4",
    "dmaker.fan.1c": "Xiaomi Pedestal Fan 1C",
    "dmaker.fan.p5": "Xiaomi Pedestal Fan P5",
    "dmaker.fan.p8": "Xiaomi Pedestal Fan P8",
    "dmaker.fan.p9": "Xiaomi Pedestal Fan P9",
    "dmaker.fan.p10": "Xiaomi Pedestal Fan P10",
    "dmaker.fan.p11": "Mijia Pedestal Fan P11",
    "dmaker.fan.p18": "Mijia Pedestal Fan P18",
    "leshow.fan.ss4": "Rosou SS4 Ventilator",
}

MANUFACTURERS: dict[str, str] = {
    "zhimi": "Smartmi",
    "deerma": "Deerma",
    "dmaker": "Dream Maker",
    "shuii": "Shuii",
    "nwt": "New Widetech",
    "airdog": "AirDog",
    "leshow": "Leshow",
}

AUXILIARY_PLATFORMS: tuple[Platform, ...] = (
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.NUMBER,
    Platform.BUTTON,
)


def get_model_name(model: str) -> str:
    """Return a friendly display name for the given model."""
    return MODEL_NAMES.get(model, model)


def get_manufacturer(model: str) -> str:
    """Return the manufacturer name derived from the model prefix."""
    prefix = model.split(".", maxsplit=1)[0]
    return MANUFACTURERS.get(prefix, "Xiaomi")


def is_supported_model(model: str) -> bool:
    """Return True if the model is supported by this integration."""
    return (
        model in HUMIDIFIER_MODELS
        or model in DEHUMIDIFIER_MODELS
        or model in FAN_MODELS
        or model.startswith(
            (
                "zhimi.airpurifier.",
                "zhimi.humidifier.",
                "zhimi.airfresh.",
                "nwt.derh.",
            )
        )
    )


def get_platforms_for_model(model: str) -> list[Platform]:
    """Return the Home Assistant platforms to load for the given model."""
    if (
        model in HUMIDIFIER_MODELS
        or model in DEHUMIDIFIER_MODELS
        or model.startswith(("zhimi.humidifier.", "nwt.derh."))
    ):
        main_platform = Platform.HUMIDIFIER
    else:
        main_platform = Platform.FAN

    return [main_platform, *AUXILIARY_PLATFORMS]
