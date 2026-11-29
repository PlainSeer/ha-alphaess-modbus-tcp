"""Decode the v1.17.1 register definitions through the normal polling decoder."""
import pytest

from custom_components.alphaess_modbus.const import SENSOR_REGISTERS
from custom_components.alphaess_modbus.coordinator import _decode_block


@pytest.mark.parametrize(
    ("address", "word", "expected"),
    [
        (0x010D, 0xFFEC, -2.0),
        (0x0110, 0xFFFF, -0.1),
        (0x0127, 0x8000, 32768),
        *[(address, 0xFFFF, 65535) for address in range(0x100C, 0x1025, 2)],
    ],
)
def test_register_signedness(address, word, expected):
    register = next(reg for reg in SENSOR_REGISTERS if reg.address == address)
    assert _decode_block(register, [word], 0) == expected
