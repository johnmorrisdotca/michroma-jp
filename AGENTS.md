# Agents: Microma JP

- **Ports.** Only 9325 to 9349 (this project's block, inside the font projects' 9300 to 9399): 9325 demo and dev server, 9326 browser tests, 9327 pictures, 9328 and up for anything else and for worktrees. Every server and Playwright run names its port explicitly.
- **Licence.** SIL Open Font License 1.1. The Latin comes from Michroma with repairs to ẞ and the twelve double-grave letters. The kana are adapted from M PLUS 2. Both notices (`OFL-Michroma.txt`, `OFL-M-PLUS-2.txt`) stay with the font wherever it ships, Michroma's first. No outline comes from any other font.
- **The font is built, never edited by hand.** `scripts/build_font.py` makes `fonts/MicromaJP-Regular.ttf` from the two pinned source fonts, and the committed file must match its output byte for byte. A change to a letter is a change to the script, with a new version number.
- **No kana is done until a person has looked at its proof.** Passing a build is not the bar.
- **Commits carry a person's name, never a tool's.** No co-author trailer naming a model or tool, and no tool or model name in a commit, pull request, code, comment or doc.
- **Versions.** Read the three-part version from `package.json`. Keep the dated changelog, specimen, TTF and WOFF2 in sync. Check that each release tag is `v` followed by the exact package version.
- **Checks.** Use a separate worktree from `origin/main`. Run `pnpm check` in the Python environment before pushing. Stage files by name, use Conventional Commits with subjects up to 50 characters and push fast-forward. Verify CI.
- **Releases.** Leave tagging and publishing to the maintainer's release process. Get approval for a new package name, first publication, major release, deprecation or licence change.
