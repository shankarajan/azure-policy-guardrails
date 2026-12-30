# azure-policy-guardrails

[![tests](https://github.com/shankarajan/azure-policy-guardrails/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/azure-policy-guardrails/actions/workflows/tests.yml)

Four small Azure Policy definitions for problems that cause real incidents: public storage, plain HTTP, open SSH and RDP, and resources nobody owns. Each starts in audit mode, so you see the impact before anything is blocked.

**Jump to:** [Start](#start) · [Architecture](#architecture) · [Policies](#policies) · [Before and after](#before-and-after) · [What can break](#what-can-break) · [Rollout](#rollout) · [Permissions](#permissions) · [Limits](#limits) · [Troubleshooting](#troubleshooting) · [Microsoft documentation](#microsoft-documentation)

## Start

You need the [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli), `jq` and a test subscription. Create one definition and assign it in audit mode:

```bash
git clone https://github.com/shankarajan/azure-policy-guardrails.git
cd azure-policy-guardrails

NAME=storage-https-only
FILE=policies/$NAME.json

az policy definition create --name "$NAME" \
  --display-name "$(jq -r .properties.displayName "$FILE")" \
  --mode "$(jq -r .properties.mode "$FILE")" \
  --rules "$(jq -c .properties.policyRule "$FILE")" \
  --params "$(jq -c .properties.parameters "$FILE")"

az policy assignment create --name "$NAME" --policy "$NAME" \
  --scope "/subscriptions/<test-subscription-id>"
```

Check results after the next evaluation:

```bash
az policy state summarize --policy-assignment storage-https-only
```

## Architecture

![Workflow from policy definition, through assignment and evaluation, to Azure resources](docs/architecture.svg)

Open and edit in draw.io: [architecture](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fazure-policy-guardrails%2Fmain%2Fdocs%2Farchitecture.drawio) · [workflow](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fazure-policy-guardrails%2Fmain%2Fdocs%2Fworkflow.drawio)

![What each policy effect does, as a flowchart](docs/workflow.svg)

## Policies

| Definition | Flags | Mode |
|---|---|---|
| [Storage: no public blobs](policies/storage-no-public-blob.json) | Accounts where anonymous blob access is not explicitly off | Indexed |
| [Storage: HTTPS only](policies/storage-https-only.json) | Accounts that accept plain HTTP | Indexed |
| [Network: no open SSH or RDP](policies/nsg-no-internet-management-ports.json) | Inbound rules opening port 22 or 3389 to the internet | All |
| [Tags: owner required](policies/require-owner-tag.json) | Resources without an owner tag | Indexed |

Each has an `effect` parameter: `Audit` (default), `Deny` or `Disabled`. The tag policy also takes `tagName`, which defaults to `owner`.

## Before and after

| Policy | Flagged | Compliant |
|---|---|---|
| No public blobs | `"allowBlobPublicAccess": true`, or not set | `"allowBlobPublicAccess": false` |
| HTTPS only | `"supportsHttpsTrafficOnly": false` | `"supportsHttpsTrafficOnly": true` |
| No open SSH or RDP | Source `Internet`, port `22` | Source is a private range, or use Azure Bastion |
| Owner tag | `"tags": {}` | `"tags": {"owner": "platform-team"}` |

## What can break

Nothing breaks in `Audit`. Before you choose `Deny`, check these:

| Policy | Who may be blocked |
|---|---|
| No public blobs | Static content served straight from storage, and older templates that omit the setting |
| HTTPS only | Old clients, and NFS file shares, which need secure transfer handled differently |
| No open SSH or RDP | Vendors or scripts that connect from the internet |
| Owner tag | Portal users, and services that create resources without tags |

`Deny` applies to new and changed resources. Existing ones keep running, but a later update to a non-compliant resource can be refused.

## Rollout

1. Assign in `Audit` to a test subscription.
2. Review what is flagged, and agree fixes with the owners.
3. Move the assignment to a wider scope, still in `Audit`.
4. Fix or exempt what remains. Give every exemption an owner and an end date.
5. Switch to `Deny` one scope at a time, starting with the least critical.
6. Keep a quick way back: setting the effect to `Audit` stops the blocking.

## Permissions

| Task | Built-in role |
|---|---|
| Create and assign policies | Resource Policy Contributor |
| Read compliance results | Reader |

These policies do not change resources, so their assignments need no managed identity.

## Limits

- The tests check structure and safe defaults. They do not deploy to Azure, so try each policy in a test subscription first.
- The network policy covers standalone rules with a single source prefix, and ports 22 and 3389 listed exactly. It does not catch ranges such as `20-25`, lists of source prefixes, or rules declared inside the network security group itself.
- The tag policy checks that a tag exists, not that its value is correct.
- Microsoft offers built-in policies for similar goals. Use a built-in one when it fits, since Microsoft maintains it.

## Troubleshooting

| Problem | Try |
|---|---|
| No compliance results yet | Evaluation takes time. Run `az policy state trigger-scan` on a small scope |
| A resource is not evaluated | Check the assignment scope, exclusions and exemptions |
| A deployment is refused | The error names the assignment. Fix the resource or request an exemption |

## File tree

```text
azure-policy-guardrails/
├── .github/workflows/tests.yml  runs the tests on every change
├── docs/               diagrams, as images and editable draw.io files
├── policies/                    one definition per file
├── tests/test_policies.py       structure and safe defaults
└── LICENSE
```

Run the tests with `python -m pip install pytest` and `python -m pytest`.

## Microsoft documentation

- [What is Azure Policy?](https://learn.microsoft.com/en-us/azure/governance/policy/overview)
- [Definition structure](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/definition-structure-basics)
- [Policy rules and array aliases](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/definition-structure-policy-rule)
- [Safe deployment of policy assignments](https://learn.microsoft.com/en-us/azure/governance/policy/how-to/policy-safe-deployment-practices)
- [Create a custom policy definition](https://learn.microsoft.com/en-us/azure/governance/policy/tutorials/create-custom-policy-definition)
- [Azure landing zones](https://github.com/Azure/Azure-Landing-Zones) and [built-in policy samples](https://github.com/Azure/azure-policy)

**Working on AWS too?** See [aws-security-guardrails](https://github.com/shankarajan/aws-security-guardrails).

## Questions and contributions

Issues and pull requests are welcome. Please leave out subscription IDs, credentials and anything confidential.

## License and trademarks

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by Microsoft. Diagrams were made with draw.io. Product names and icons belong to their owners.
