# Optional Windows release

The local build has no Steam dependency. No SDK, account credentials, App ID or publishing automation belongs in this scaffold.

1. Test the executable and separate PCK from a clean local directory without Steam. Keep release saves and machine settings separate.
2. Audit the [asset register](licenses/Assets.md), license notices, generated content and store materials.
3. If releasing, configure a private SteamPipe branch using the tested Windows output only. Keep credentials outside the repository.
4. Add an optional platform adapter only if needed. For Auto-Cloud include release save data and handle user separation. Exclude debug slots, machine settings and temporary files.
5. Test offline startup and recovery again. Verify current requirements in [Steamworks](https://partner.steamgames.com/doc/home).
