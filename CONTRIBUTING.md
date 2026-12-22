# Maintaining the suite

Create a short-lived branch, make one focused change and open a pull request. Include the affected workflow, expected result, verification steps and any compatibility or privacy impact. Use made-up examples only. Report private data exposure directly to the repository owner without reposting the content.

Run the commands in the [README](README.md) in a clean Python 3.11+ environment. Check the extracted archives too. Keep score.py consistent across the three scoring workflows. When changing the rubric, update all corresponding references, add a test and document how comparisons across versions should be handled.

## Release checklist

1. Use a patch for corrections, a minor version for compatible features and a major version for incompatible changes. Update VERSION, both plugin.json manifests and CHANGELOG.md. Update versioned links in README.md and docs/setup.md. Keep the quality review and Python checker identical in all three resume workflows and the standalone file. Keep Resume-Review-Suite.md self-contained and aligned with the individual workflows.
2. Review MANIFEST.txt line by line. Add only named source files and the blank tracker. Keep the manifest itself listed in sorted order. Check the workbook, filenames, links, metadata and archives for personal data. Never package a populated tracker, real resume, private formatting specification, secret or output directory.
3. Run tests and package from a clean working tree. Inspect the standalone Markdown file, five individual archives, combined source and SHA256SUMS. Smoke-test a fictional WebSphere review, a changed JD, a private layout with missing inputs, an unconfirmed submission and a duplicate.
4. Merge after review. For a manual release, use a verified clean commit on main. Publish a new version tag with Resume-Review-Suite.md, the eight ZIPs and the checksum file. Do not replace a published tag. Mark previews as prereleases.
5. Download one archive and verify its checksum and contents. Keep the last known good release accessible. For a regression revert the change on a branch, retest and publish a new patch.

## Next milestones

- Validate the suite against a larger fictional set of role-specific cases and add cross-host acceptance checks.
- Test concurrent workbook updates in an approved sandbox and add migration support for larger tracking volumes.
- Evaluate accessibility, localized date formats and reproducible document comparison across editors.
