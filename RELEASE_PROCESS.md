# Release Process

1. Update code and verify CLI generation with a known SMILES.
2. Bump version metadata: python bump_version.py --display v1.1 --tag v110
3. Build the portable GUI: python build_release.py --tag v110
4. Check dist/ and releases/ outputs.
5. Commit the new version locally.
6. Push to GitHub only after the local version is validated.
