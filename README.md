# Patch Tuesday Alert (GitHub Action)

Get Microsoft's monthly Patch Tuesday summary in Slack, Microsoft Teams or a GitHub issue, automatically: how many fixes, how many are Critical, and which vulnerabilities were **already being exploited** before the patch.

The data comes from the free [Optanik Patch Tuesday tracker](https://optanik.com/patch-tuesday), which reads Microsoft's Security Update Guide every few hours.

## Use it

Create `.github/workflows/patch-tuesday.yml` in any repository:

```yaml
name: Patch Tuesday
on:
  schedule:
    - cron: "0 20 8-14 * 2"   # second Tuesday of the month, 20:00 UTC (after Microsoft's ~17:00 UTC release)
  workflow_dispatch:

jobs:
  alert:
    runs-on: ubuntu-latest
    permissions:
      issues: write          # only needed for create-issue
    steps:
      - uses: Optanik/patch-tuesday-action@v1.0.0
        with:
          slack-webhook-url: ${{ secrets.SLACK_WEBHOOK_URL }}
          # teams-webhook-url: ${{ secrets.TEAMS_WEBHOOK_URL }}
          # create-issue: "true"
```

GitHub's cron can't say "second Tuesday", so `8-14 * 2` runs on any Tuesday from the 8th to the 14th, which is always the second Tuesday.

## Inputs

| Input | Required | What it does |
|---|---|---|
| `slack-webhook-url` | no | Slack [incoming webhook](https://api.slack.com/messaging/webhooks); keep it in a secret |
| `teams-webhook-url` | no | Teams Workflows / incoming webhook URL; keep it in a secret |
| `create-issue` | no | `"true"` opens an issue in this repo with the summary |
| `github-token` | no | Token for `create-issue` (defaults to the workflow token) |
| `feed-url` | no | RSS feed to read (defaults to `https://optanik.com/patch-tuesday/feed.xml`) |

## Outputs

`title`, `link` and `summary`, for your own steps (email, ticket system, chat).

## Also available

- [Linux security updates feed](https://optanik.com/linux-security-updates/feed.xml) (Ubuntu USNs, Critical Red Hat CVEs) and [macOS security updates feed](https://optanik.com/macos-security-updates/feed.xml): point `feed-url` at either to get their newest item.
- Patching the machines, not just hearing about it: [Optanik](https://optanik.com) patches Windows, Linux and macOS from one console, free for up to 30 computers at home.

## License

MIT
