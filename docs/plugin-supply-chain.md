# Plugin supply chain

Electron Cash Docker bundles one external plugin. The [plugin manifest](../plugins.json)
defines exactly which archive and packaged ZIP the build accepts.

| Setting | Value |
| --- | --- |
| Plugin | [Flipstarter Helper](https://gitlab.com/flipstarter/flipstarter-electron-cash) |
| Release archive | [`v1.5.0`](https://gitlab.com/flipstarter/flipstarter-electron-cash/-/archive/v1.5.0/flipstarter-electron-cash-v1.5.0.tar.gz) |
| Plugin metadata version | `1.5` |
| Availability | Enabled in the Qt GUI only |
| SHA-256 fields | `archive_sha256` for the source archive and `sha256` for the ZIP |

## Build verification

The [Docker build](../docker/Dockerfile) runs the [plugin builder](../docker/plugins/build_plugins.sh)
before copying the plugin into the runtime image.

1. Look for `<archive_sha256>.tar.gz` in the BuildKit cache. If absent, download the exact HTTPS archive from the manifest.
2. Verify the archive hash before extraction, including on cache hits.
3. Check the directory layout and plugin metadata against the manifest.
4. Create a deterministic ZIP with fixed timestamps and sorted entries.
5. Verify the ZIP hash before copying it into the image.

> [!IMPORTANT]
> A missing or malformed hash, a digest mismatch or an invalid cache entry
> (including a symbolic link) stops the build. The builder never switches to
> a different release or download URL.

## Runtime verification

The entrypoint verifies the image ZIP again before installing it in the
network-specific Electron Cash `external_plugins` directory. A mismatched
existing volume copy is removed before the verified artifact is atomically
installed. The runtime never downloads plugins. Electron Cash then discovers the
ZIP through its normal external-plugin loader and validates the plugin manifest.

Flipstarter Helper provides no headless commands or protocol implementation.
It leaves Electron Cash's wallet encryption and signing rules unchanged.

## Updating the plugin

Review the [upstream releases](https://gitlab.com/flipstarter/flipstarter-electron-cash/-/tags)
and run the following steps from the repository root in order.

1. Identify and review the intended upstream Flipstarter release/tag.
2. Update `source`, `artifact` and `archive_root` in the manifest. Set `version` to the version declared by the plugin.
3. Download or otherwise obtain that exact upstream archive.
4. Independently calculate and review the archive SHA-256.
5. Update `archive_sha256` with that reviewed digest.
6. Generate the ZIP in a temporary directory with the production builder.

   ```bash
   temporary=$(mktemp -d) &&
     PLUGIN_OUTPUT_DIR="$temporary" bash docker/plugins/build_plugins.sh --generate-hashes
   ```

7. Independently calculate and review the SHA-256 of the resulting ZIP.
8. Update `sha256` with the reviewed digest.
9. In the same shell, rerun the production builder with verification enabled.

   ```bash
   PLUGIN_OUTPUT_DIR="${temporary:?Create the temporary directory first}" bash docker/plugins/build_plugins.sh
   ```

10. Run the [wrong-hash test](../tests/test_plugin_distribution.py) and confirm that the builder rejects the artifact.
11. Run the [Electron Cash plugin discovery and loading test](../tests/test_flipstarter_plugin.py).
12. Review the complete source and configuration diff before accepting the update.

Remove the temporary output directory after review. Verification must work
without a prebuilt ZIP in the repository.

> [!NOTE]
> SHA-256 checks establish whether the artifacts match the reviewed files.
> They cannot tell you whether the plugin code contains vulnerabilities.
