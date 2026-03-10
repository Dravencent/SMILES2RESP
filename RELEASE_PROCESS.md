# Release Process 
 
1. Verify tests and CLI generation with a known SMILES. 
2. Bump version metadata: python bump_version.py --display v1.2 --tag v120 
3. Build the portable GUI: python build_release.py --tag v120 
4. Check dist/ and releases/ outputs. 
5. Commit the verified release locally before any push.
