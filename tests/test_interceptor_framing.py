"""Regression tests for the activation-code interceptor's message reassembly.

These guard against a bug where the final (EOF) BLE chunk's payload was dropped,
truncating the captured activation code. See ifit/interceptor/_discovery.py.
"""

import pytest

pytest.importorskip("bless", reason="interceptor requires the 'server' extra (bless)")

from ifit.client.protocol import (
    Command,
    SportsEquipment,
    build_request,
    build_write_messages,
)
from ifit.interceptor._discovery import BLE_UUIDS, ActivationCodeDiscovery


class _TxChar:
    """Minimal stand-in for the bless characteristic passed to the write handler."""

    uuid = BLE_UUIDS["tx"]


async def _feed(discovery: ActivationCodeDiscovery, payload: bytes) -> list[bytes]:
    """Encode an ENABLE request, replay its chunks, and return forwarded requests."""
    forwarded: list[bytes] = []

    async def capture(request: bytes) -> None:
        forwarded.append(bytes(request))

    discovery._forward_to_treadmill = capture  # type: ignore[method-assign]  # noqa: SLF001

    request = build_request(SportsEquipment.GENERAL, Command.ENABLE, payload)
    for message in build_write_messages(request):
        await discovery._handle_app_write(_TxChar(), bytes(message))  # noqa: SLF001
    return forwarded


# A real 36-byte activation payload spans three BLE chunks (header + two + EOF).
_REAL_CODE = "0400ee4490ea42a8f456b62c88e25ad03c8e1e94e07af278c446c67cf872eaa080020000"


@pytest.mark.parametrize(
    "payload_hex",
    [
        _REAL_CODE,  # full activation code, multi-chunk
        "abcd",  # tiny: single chunk also marked EOF
        "0011223344556677",  # single chunk, 8 bytes
        "00112233445566778899aabbccddeeff1011",  # exactly 18 bytes: two-chunk boundary
    ],
)
async def test_enable_payload_round_trips(payload_hex: str) -> None:
    """The reassembled payload and forwarded request match the originals exactly."""
    payload = bytes.fromhex(payload_hex)
    discovery = ActivationCodeDiscovery("1a2b")

    forwarded = await _feed(discovery, payload)

    # The captured activation code is the complete payload, not a truncated prefix.
    assert discovery.activation_code == payload_hex
    # The request proxied to the treadmill is byte-identical to what the app sent.
    expected = build_request(SportsEquipment.GENERAL, Command.ENABLE, payload)
    assert forwarded == [expected]
