# Dying Light Platinum Edition — VER40 test build

This fork adds a reproducible GitHub Actions build for Dying Light Platinum Edition (`01008C8012920000`) using the merged upstream profile from Peanuts Native PR #2393.

## Target

- Peanuts Native source line: 0.2.1
- Dying Light update: `v327680` / `1.0.5`
- Main build ID: `8c93b930348c978708ae9e6bc0c9cca9`
- `subsdk0`: `434729719bfacada3bd0ed4842a10e55`
- `sdk`: `dfa12b7019fffbe725fa4b4f1335988c`
- Switch Title ID: `01008C8012920000`

## Included compatibility work

The upstream PR profile includes the 39-bit address-space selection and memory reservation, the Friends service fallback, the client-owned movie-frame buffer handling, and the Dying Light dual-source pixel-shader list. The profile's generated shader tables (`shader_map.tsv`, `shader_pairs.tsv`, `dual_want.tsv`, and related files) are used by the current source build.

The old 0.1.9 Codetz APK contains a binary `assets/profiles/01008C8012920000.pairs` blob. It is deliberately not copied into the new APK: the current source has a newer, explicit profile/table format from the merged upstream change, and blindly transplanting a legacy binary into the 0.2.1 source would be an unverified format downgrade. The original APKs are left untouched.

## Build output

GitHub Actions builds a separate test package:

- Application ID: `dev.nxnative.android.dyinglightver40`
- APK: `DyingLight-PeanutsNative-VER40-test.apk`
- Debug-signed; installs alongside the official app and cannot replace its data or signature.
- The release contains the APK and SHA-256 checksum.

The build workflow verifies profile consistency and APK signature. A successful compile is not proof of gameplay compatibility: a physical-device boot, movies, menus, lighting, and a saved-game continuation still need testing with the user's own game dump. No ROM, game assets, `.nsp`, keys, or extracted game data belong in this repository or release.

## Source and credit

- Original project: https://github.com/igawa6/peanuts-native
- Dying Light support: https://github.com/igawa6/peanuts-native/pull/2393
- This is an independent VER40 test build, not an official upstream release.
