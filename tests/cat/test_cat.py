"""Smoke tests for the Cat Messenger layer.

These do not place a call and do not touch a network. They pin the three
cross-repository contracts this fork depends on:

- the join payload ntgcalls produces is the shape cat-server's
  `parseGroupCallJoinPayload` accepts,
- the phone `Protocol` ntgcalls advertises passes cat-server's
  `validateProtocol` and can negotiate one of its preferred library versions,
- a catethon client is recognised by the fork's MTProto adapter.
"""

import asyncio
import json

import ntgcalls
import pytest

from cattgcalls.cat import CatCallsSettings
from cattgcalls.cat import from_env
from cattgcalls.cat import prepare
from cattgcalls.mtproto import BridgedClient


@pytest.fixture()
def event_loop_for_pytgcalls():
    # PyTgCalls.__init__ calls asyncio.get_event_loop(); constructing it in a
    # plain (non-async) context needs a loop set, as it would inside an app.
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()
    asyncio.set_event_loop(None)


def test_join_payload_matches_cat_server_parser():
    async def make():
        binding = ntgcalls.NTgCalls()
        return await binding.create_call(1)

    payload = json.loads(asyncio.run(make()))
    # cat-server/internal/rpc/convert_phone_group.go: groupCallJoinPayload
    assert payload['ufrag']
    assert payload['pwd']
    assert isinstance(payload['ssrc'], int) and payload['ssrc'] != 0
    fingerprints = {fp['hash']: fp for fp in payload['fingerprints']}
    assert 'sha-256' in fingerprints
    # The SFU is the DTLS client; the joining endpoint must be passive.
    assert fingerprints['sha-256']['setup'] == 'passive'
    groups = payload.get('ssrc-groups', [])
    assert groups, 'a group call join must carry source groups'
    assert {g['semantics'] for g in groups} <= {'SIM', 'FID'}
    for group in groups:
        assert all(isinstance(s, int) for s in group['sources'])


def test_ntgcalls_protocol_satisfies_cat_server_validation():
    protocol = ntgcalls.NTgCalls().get_protocol()
    # cat-server/internal/app/phone/service.go: validateProtocol
    assert protocol.min_layer <= protocol.max_layer
    assert protocol.max_layer >= 65
    assert protocol.udp_p2p or protocol.udp_reflector
    assert protocol.library_versions
    # negotiateProtocol prefers one of these when both sides offer it; 9.0.0 is
    # the version the desktop client also registers.
    assert '9.0.0' in protocol.library_versions


def test_prepare_binds_catethon_client(event_loop_for_pytgcalls):
    from catethon.sessions import MemorySession

    settings = from_env({})
    assert isinstance(settings, CatCallsSettings)
    assert settings.host and settings.port and settings.dc_id

    bundle = prepare(MemorySession(), settings=settings)
    assert BridgedClient.package_name(bundle.client) == 'catethon'
    assert bundle.client.session.dc_id == settings.dc_id
    assert bundle.client.session.server_address == settings.host
    assert bundle.client.session.port == settings.port
    assert bundle.calls.mtproto_client is bundle.client


def test_settings_precedence():
    settings = from_env(
        {
            'CATCALLS_SESSION': 'calls.session',
            'SESSION': 'ignored.session',
            'CATCALLS_HOST': '127.0.0.1',
            'CATCALLS_PORT': '30098',
            'CATCALLS_WORKERS': '3',
        }
    )
    assert settings.session == 'calls.session'
    assert settings.host == '127.0.0.1'
    assert settings.port == 30098
    assert settings.workers == 3

    fallback = from_env({'SESSION': 'shared.session'})
    assert fallback.session == 'shared.session'
    assert fallback.port == 30001
