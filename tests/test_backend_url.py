"""The backend address saved in the options form is the one that is used and shown again."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components import speaker_recognition as integration
from custom_components.speaker_recognition import config_flow
from custom_components.speaker_recognition.const import CONF_BACKEND_URL, DEFAULT_BACKEND_URL

pytestmark = pytest.mark.asyncio

CASES = [
    ({CONF_BACKEND_URL: "http://old"}, {CONF_BACKEND_URL: "http://new"}, "http://new"),
    ({CONF_BACKEND_URL: "http://old"}, {}, "http://old"),
    ({}, {}, DEFAULT_BACKEND_URL),
]


@pytest.mark.parametrize(("data", "options", "expected"), CASES)
async def test_setup_uses_the_saved_address(data, options, expected):
    entry = MagicMock(data=data, options=options)
    with patch.object(integration, "SpeakerRecognition") as recognition_class:
        assert await integration.async_setup_main_entry(MagicMock(), entry)
    assert recognition_class.call_args.args[2] == expected


@pytest.mark.parametrize(("data", "options", "expected"), CASES)
async def test_options_form_shows_the_address_in_use(data, options, expected):
    flow = SimpleNamespace(
        hass=MagicMock(),
        config_entry=MagicMock(data=data, options=options),
        async_show_form=lambda **form: form,
    )
    with patch.object(config_flow, "_build_voice_samples_schema", AsyncMock(return_value=list)):
        form = await config_flow.SpeakerRecognitionOptionsFlow.async_step_main_options(flow)
    shown = {str(key): key.default() for key in form["data_schema"].schema}
    assert shown[CONF_BACKEND_URL] == expected
