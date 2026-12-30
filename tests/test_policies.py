"""Keep the definitions well formed. These tests do not deploy to Azure."""

import json
from pathlib import Path

import pytest

POLICIES = sorted(Path("policies").glob("*.json"))
README = Path("README.md").read_text(encoding="utf-8")


@pytest.fixture(params=POLICIES, ids=lambda path: path.stem)
def policy(request):
    return json.loads(request.param.read_text())["properties"]


def test_starts_in_audit(policy):
    effect = policy["parameters"]["effect"]
    assert effect["defaultValue"] == "Audit"
    assert set(effect["allowedValues"]) == {"Audit", "Deny", "Disabled"}
    assert policy["policyRule"]["then"]["effect"] == "[parameters('effect')]"


def test_has_description_and_version(policy):
    assert policy["displayName"] and policy["description"]
    assert policy["metadata"]["category"] and policy["metadata"]["version"]
    assert policy["mode"] in {"All", "Indexed"}


@pytest.mark.parametrize("path", POLICIES, ids=lambda path: path.stem)
def test_is_documented(path):
    assert f"policies/{path.name}" in README


def test_policies_were_found():
    assert POLICIES
