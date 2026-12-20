# PURR 1.5: compatibility acceptance (isolated localhost)

This is a release gate, not a release or a migration of production records. Use the exact shipped 1.0 RC checkout as source; point the candidate argument at the proposed release checkout.

## Run

Requires Python with Playwright, plus a working Chromium executable/distribution. No hosting or marketplace credentials are needed.

```sh
CHROMIUM=/tmp/chromium python -B -u purr_cross_version.py \
  ../road-to-100-rc/purr ../road-to-130-trial/purr \
  --expect-version 1.3.0-alpha.1
```

For release acceptance, replace the candidate directory and version with the real 1.5 checkout and its exact `/healthz` version string. Keep the 1.0 baseline fixed. A provisional pass is not a pass against future 1.5 code. If the preview gate class/route is renamed before release, update the runner's candidate adapter rather than skipping the gated leg.

## Gates

1. **Real baseline save.** Fresh browser/SQLite, exact 1.0 health version, default character with no weapon. Follow normal UI: defend against the first shadow, spare it, help Liska, defeat the wolf, return to the camp and craft the bone claw. Reload in 1.0; verify persisted identity, position, quest, XP, HP, currency, inventory, stats and equipment.
2. **Old session + age notice.** Stop 1.0. Start the candidate on the same origin and temporary database, using the candidate's actual gated preview handler. Browser still carries its own 1.0 cookie. Before accepting, the game DOM is absent, `/state` and `/world` return 403, and neither cookie nor database row changes. Accept through the displayed button and verify the same identity and gameplay snapshot; no duplicate row.
3. **Continue and save after upgrade.** Switch portrait to landscape, verify no horizontal overflow and saved state unchanged. Rest at the camp in the ordinary UI. Reload in landscape, then return to portrait. The rest persists, along with the old quest, currency, gear and identity. The confirmed age gate must not reappear.
4. **Clean parallel session.** A second browser context uses the actual candidate age notice and sees a genuinely new character with a distinct ID and no inherited gear. Existing migrated session remains intact.
5. **Isolation by construction.** Both subprocesses use the exact source directories in read-only usage, write only a disposable SQLite save, inherit no DB/billing/session secrets, and bind to one ephemeral localhost port; Chromium requests outside localhost are blocked. The runner checks database rows read-only; it never creates or edits gameplay fixtures. No production service, user save or publish step is involved.

This supplements rather than replaces the existing `release_save100_test.py` (0.90 → candidate), `preview110_test.py` (new preview, character movements and actual voice), and `landscape_test.py` (broader layout/input). It does not certify PostgreSQL, cross-domain cookie transfer, different-device recovery, signed checkpoint import, marketplace, Telegram/Yandex, browser audio hardware or a real age/ID check. Do not treat successful review data migration as authority to deploy.
