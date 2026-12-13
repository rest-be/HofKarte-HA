"""Gemeinsame Test-Fixtures für die HofKarte-Tests."""

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Aktiviert das Laden von Custom Integrations in allen Tests.

    ``enable_custom_integrations`` wird von
    ``pytest-homeassistant-custom-component`` bereitgestellt. Ohne diese
    Fixture ignoriert Home Assistant in Tests standardmässig alle
    ``custom_components``.
    """
    yield


@pytest.fixture(autouse=True)
def osm_cache_leeren():
    """Der Overpass-In-Memory-Cache (Befund F14) darf nicht zwischen Tests
    durchschlagen."""
    from custom_components.hofkarte import osm_info

    osm_info._cache_leeren()
    yield
    osm_info._cache_leeren()


@pytest.fixture(autouse=True)
def coordinator_mit_config_entry(hass, monkeypatch):
    """Coordinatoren in Unit-Tests erhalten automatisch eine Config Entry.

    Neuere Home-Assistant-Versionen verlangen für
    ``async_config_entry_first_refresh`` einen Coordinator mit Config Entry im
    Zustand ``SETUP_IN_PROGRESS`` (sonst ``ConfigEntryError``). Die
    Produktionsklasse bekommt ihre Entry immer von ``async_setup_entry``;
    die vielen direkten Konstruktoraufrufe in den Unit-Tests ergänzen wir hier
    zentral, statt jeden Aufruf anzupassen.
    """
    from homeassistant.config_entries import ConfigEntryState
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hofkarte.const import DOMAIN
    from custom_components.hofkarte.coordinator import HofKarteUpdateCoordinator

    original = HofKarteUpdateCoordinator.__init__

    def _init(self, hass_, provider, *args, **kwargs):
        if kwargs.get("config_entry") is None and len(args) < 4:
            entry = MockConfigEntry(domain=DOMAIN, title="HofKarte (Test)")
            entry.add_to_hass(hass_)
            entry.mock_state(hass_, ConfigEntryState.SETUP_IN_PROGRESS)
            kwargs["config_entry"] = entry
        original(self, hass_, provider, *args, **kwargs)

    monkeypatch.setattr(HofKarteUpdateCoordinator, "__init__", _init)
    yield
