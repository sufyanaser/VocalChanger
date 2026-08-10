# Security Policy

## Supported versions

Security fixes are applied to the latest published NAS VocalChanger version.

| Version | Supported |
| --- | --- |
| V05 | Yes |
| V04 and earlier | No |

## Reporting a vulnerability

Do not disclose suspected vulnerabilities in a public issue. Use the repository's **Security** tab to submit a private report through GitHub Security Advisories.

Include the application version, Windows and WSL versions, affected engine, reproduction steps, impact, and sanitized logs. Do not attach private recordings, reference voices, model files, credentials, or access tokens.

## Release and update trust

Official builds are published through this repository's GitHub Releases with a matching `SHA256SUMS` asset. The updater must verify the downloaded executable against that checksum before replacement. Treat an update without a matching checksum as untrusted.
