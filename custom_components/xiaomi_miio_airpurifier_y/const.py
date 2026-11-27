"""Constants for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from homeassistant.const import Platform

DOMAIN = "xiaomi_miio_airpurifier_y"

CONF_MODEL = "model"
CONF_RETRIES = "retries"

DEFAULT_NAME = "Xiaomi Miio Device"
DEFAULT_RETRIES = 20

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
        return [Platform.HUMIDIFIER]
    return [Platform.FAN]
