# Postfiatd VaultWithdraw Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/VaultWithdraw.cpp` L34-L55 preflight: zero VaultID temMALFORMED; non-positive amount temBAD_AMOUNT; zero Destination temMALFORMED.
- VaultWithdraw.cpp L57-L112 preclaim: vault missing tecNO_ENTRY; amount must be vault asset OR share MPT else tecWRONG_ASSET; canTransfer; withdrawal policy must be first-come-first-serve else tefINTERNAL; canWithdraw; WeakAuth self / StrongAuth third-party; frozen destination asset and frozen shares blocked.
- VaultWithdraw.cpp L114-L276 doApply: private flag intentionally not checked (share = indefinite withdraw right); fixed-assets or fixed-shares conversion, zero shares tecPRECISION_LOSS, overflow tecPATH_DRY; holder shares bound and AssetsAvailable liquidity bound tecINSUFFICIENT_FUNDS; totals decremented, shares returned fee-waived, empty share MPToken removed (except owner), doWithdraw to destination.

## Findings
- F1 (medium): liquidity bound is AssetsAvailable, not AssetsTotal — pledged assets cannot be withdrawn (first-come-first-serve bank-run ordering).
- F2 (low): private-vault membership revocation does not block withdrawal by existing shareholders.
- F3 (low): third-party destination requires StrongAuth consent.
- F4 (info): empty share MPToken cleanup skipped for vault owner.

## Claim-to-evidence index
- Preflight shape: [source-derived] VaultWithdraw.cpp#L34-L55; cases zero-vault-id, amount-zero, dst-zero, preflight-ok.
- Asset-or-share amount: [source-derived] VaultWithdraw.cpp#L63-L68; cases wrong-asset, by-asset-ok, by-share-ok.
- Transfer/policy/freeze gates: [source-derived] VaultWithdraw.cpp#L70-L112; cases non-transferable, bad-policy, frozen-destination, frozen-shares, vault-missing.
- Share redemption math: [modelled] VaultWithdraw.cpp#L140-L188; cases redeem-pro-rata, redeem-precision-loss.
- Liquidity bounds: [source-derived] VaultWithdraw.cpp#L190-L218; cases insufficient-shares, vault-illiquid, withdraw-ok.
- Account deletion interaction: [source-derived] gone vault tecNO_ENTRY; case account-deletion-vault-gone. [unsupported] live deleted-vault state.
- Resource exhaustion: [modelled] fee-bounded withdraw count; cases resource-exhaustion-1000-withdraws, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/vaultwithdraw.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
